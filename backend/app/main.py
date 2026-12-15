from datetime import datetime, timedelta, timezone
import hashlib
import secrets

from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import COOKIE_SECURE, FRONTEND_ORIGIN
from .database import get_db
from .models import Assessment, Attempt, Group, GroupMember, HintEvent, Question, ScoreEvent, SolutionPlan, Submission, User
from .schemas import AssessmentCreate, CodeInput, GroupCreate, HintInput, JoinInput, LoginInput, PlanInput, QuestionCreate, UserCreate
from .security import current_user, hash_password, issue_session, verify_password
from .services.ai import create_hint
from .services.runner import execute
from .services.scoring import DEDUCTIONS, complexity_hint_eligible, score

app = FastAPI(title="Zyveniq API", version="0.1.0", description="Learning with purpose through evidence-based coding practice.")
allowed_origins = {FRONTEND_ORIGIN}
if FRONTEND_ORIGIN == "http://localhost:3000":
    allowed_origins.add("http://127.0.0.1:3000")
elif FRONTEND_ORIGIN == "http://127.0.0.1:3000":
    allowed_origins.add("http://localhost:3000")
app.add_middleware(CORSMiddleware, allow_origins=sorted(allowed_origins), allow_credentials=True, allow_methods=["GET", "POST", "PATCH", "DELETE"], allow_headers=["Content-Type", "Idempotency-Key"])


def user_json(user: User):
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}


def question_json(question: Question, include_private: bool = False):
    result = {"id": question.id, "title": question.title, "statement": question.statement, "difficulty": question.difficulty, "topic": question.topic, "tags": question.tags, "constraints": question.constraints, "examples": question.examples, "starter_code": question.starter_code, "max_score": question.max_score, "version": question.version}
    if include_private:
        result["test_cases"] = question.test_cases
    return result


def require_group_admin(db: Session, group_id: str, user: User):
    member = db.scalar(select(GroupMember).where(GroupMember.group_id == group_id, GroupMember.user_id == user.id))
    if not member or member.role != "admin":
        raise HTTPException(403, "Group administrator access required.")
    return member


def owned_attempt(db: Session, attempt_id: str, user: User):
    attempt = db.get(Attempt, attempt_id)
    if not attempt or attempt.user_id != user.id:
        raise HTTPException(404, "Attempt not found.")
    return attempt


@app.get("/api/v1/health")
def health(db: Session = Depends(get_db)):
    db.execute(select(1))
    return {"status": "ok", "database": "connected"}


@app.post("/api/v1/auth/register", status_code=201)
def register(payload: UserCreate, response: Response, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "An account with this email already exists.")
    user = User(name=payload.name.strip(), email=email, password_hash=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    response.set_cookie("thinkcode_session", issue_session(user.id), httponly=True, secure=COOKIE_SECURE, samesite="lax", max_age=86400, path="/")
    return user_json(user)


@app.post("/api/v1/auth/login")
def login(payload: LoginInput, response: Response, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email.strip().lower()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Email or password is incorrect.")
    response.set_cookie("thinkcode_session", issue_session(user.id), httponly=True, secure=COOKIE_SECURE, samesite="lax", max_age=86400, path="/")
    return user_json(user)


@app.post("/api/v1/auth/logout")
def logout(response: Response):
    response.delete_cookie("thinkcode_session", path="/")
    return {"ok": True}


@app.get("/api/v1/auth/me")
def me(user: User = Depends(current_user)):
    return user_json(user)


@app.get("/api/v1/questions")
def list_questions(q: str = "", topic: str = "", db: Session = Depends(get_db)):
    query = select(Question).where(Question.visibility == "public")
    if q:
        query = query.where(Question.title.ilike(f"%{q[:80]}%"))
    if topic:
        query = query.where(Question.topic == topic[:80])
    return [question_json(question) for question in db.scalars(query.order_by(Question.title).limit(100)).all()]


@app.post("/api/v1/questions", status_code=201)
def create_question(payload: QuestionCreate, db: Session = Depends(get_db), user: User = Depends(current_user)):
    question = Question(created_by=user.id, **payload.model_dump())
    db.add(question)
    db.commit()
    db.refresh(question)
    return question_json(question)


@app.get("/api/v1/questions/{question_id}")
def get_question(question_id: str, db: Session = Depends(get_db)):
    question = db.get(Question, question_id)
    if not question or question.visibility != "public":
        raise HTTPException(404, "Question not found.")
    return question_json(question)


@app.post("/api/v1/groups", status_code=201)
def create_group(payload: GroupCreate, db: Session = Depends(get_db), user: User = Depends(current_user)):
    code = secrets.token_urlsafe(8)[:10].upper()
    group = Group(name=payload.name, description=payload.description, join_code_hash=hashlib.sha256(code.encode()).hexdigest(), created_by=user.id)
    db.add(group)
    db.flush()
    db.add(GroupMember(group_id=group.id, user_id=user.id, role="admin"))
    db.commit()
    return {"id": group.id, "name": group.name, "description": group.description, "join_code": code, "member_count": 1}


@app.get("/api/v1/groups")
def list_groups(db: Session = Depends(get_db), user: User = Depends(current_user)):
    memberships = db.scalars(select(GroupMember).where(GroupMember.user_id == user.id)).all()
    return [{"id": m.group_id, "name": db.get(Group, m.group_id).name, "role": m.role} for m in memberships if db.get(Group, m.group_id)]


@app.post("/api/v1/groups/{group_id}/join")
def join_group(group_id: str, payload: JoinInput, db: Session = Depends(get_db), user: User = Depends(current_user)):
    group = db.get(Group, group_id)
    digest = hashlib.sha256(payload.join_code.strip().upper().encode()).hexdigest()
    if not group or not secrets.compare_digest(digest, group.join_code_hash):
        raise HTTPException(404, "Group or join code not found.")
    if db.scalar(select(GroupMember).where(GroupMember.group_id == group_id, GroupMember.user_id == user.id)):
        return {"id": group_id, "name": group.name, "status": "already_joined"}
    db.add(GroupMember(group_id=group_id, user_id=user.id, role="member"))
    db.commit()
    return {"id": group_id, "name": group.name, "status": "joined"}


@app.get("/api/v1/groups/{group_id}/members")
def group_members(group_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    require_group_admin(db, group_id, user)
    members = db.scalars(select(GroupMember).where(GroupMember.group_id == group_id)).all()
    return [{"user": user_json(db.get(User, m.user_id)), "role": m.role, "joined_at": m.joined_at} for m in members]


@app.patch("/api/v1/groups/{group_id}/members/{user_id}")
def set_member_role(group_id: str, user_id: str, role: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    require_group_admin(db, group_id, user)
    if role not in {"member", "admin"}:
        raise HTTPException(422, "Role must be member or admin.")
    member = db.scalar(select(GroupMember).where(GroupMember.group_id == group_id, GroupMember.user_id == user_id))
    if not member:
        raise HTTPException(404, "Member not found.")
    if member.role == "admin" and role == "member" and len(db.scalars(select(GroupMember).where(GroupMember.group_id == group_id, GroupMember.role == "admin")).all()) <= 1:
        raise HTTPException(409, "A group must retain at least one administrator.")
    member.role = role
    db.commit()
    return {"user_id": user_id, "role": role}


@app.delete("/api/v1/groups/{group_id}/members/{user_id}")
def remove_member(group_id: str, user_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    require_group_admin(db, group_id, user)
    member = db.scalar(select(GroupMember).where(GroupMember.group_id == group_id, GroupMember.user_id == user_id))
    if not member:
        raise HTTPException(404, "Member not found.")
    if member.role == "admin" and len(db.scalars(select(GroupMember).where(GroupMember.group_id == group_id, GroupMember.role == "admin")).all()) <= 1:
        raise HTTPException(409, "Transfer administrator access before removing the last administrator.")
    db.delete(member)
    db.commit()
    return {"ok": True}


@app.post("/api/v1/attempts", status_code=201)
def start_attempt(question_id: str, mode: str = "learning", db: Session = Depends(get_db), user: User = Depends(current_user)):
    question = db.get(Question, question_id)
    if not question or question.visibility != "public":
        raise HTTPException(404, "Question not found.")
    if mode not in {"learning", "independent"}:
        raise HTTPException(409, "Formal assessment attempts can only be started from an authorized assessment. Timed assessment start is not enabled in this pilot.")
    attempt = Attempt(user_id=user.id, question_id=question_id, mode=mode)
    db.add(attempt)
    db.commit()
    return {"id": attempt.id, "question": question_json(question), "mode": mode, "status": attempt.status}


@app.post("/api/v1/attempts/{attempt_id}/plan", status_code=201)
def save_plan(attempt_id: str, payload: PlanInput, db: Session = Depends(get_db), user: User = Depends(current_user)):
    attempt = owned_attempt(db, attempt_id, user)
    if attempt.status != "active":
        raise HTTPException(409, "This attempt is already submitted.")
    version = (db.scalar(select(SolutionPlan.version).where(SolutionPlan.attempt_id == attempt_id).order_by(SolutionPlan.version.desc()).limit(1)) or 0) + 1
    plan = SolutionPlan(attempt_id=attempt.id, version=version, **payload.model_dump())
    db.add(plan)
    db.commit()
    return {"id": plan.id, "version": version, "created_at": plan.created_at}


@app.get("/api/v1/attempts/{attempt_id}/plan")
def get_plans(attempt_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    owned_attempt(db, attempt_id, user)
    plans = db.scalars(select(SolutionPlan).where(SolutionPlan.attempt_id == attempt_id).order_by(SolutionPlan.version)).all()
    return [{"version": p.version, "understanding": p.understanding, "approach": p.approach, "data_structures": p.data_structures, "structure_reason": p.structure_reason, "time_complexity": p.time_complexity, "space_complexity": p.space_complexity, "edge_cases": p.edge_cases, "created_at": p.created_at} for p in plans]


@app.post("/api/v1/attempts/{attempt_id}/run")
async def run_code(attempt_id: str, payload: CodeInput, db: Session = Depends(get_db), user: User = Depends(current_user)):
    attempt = owned_attempt(db, attempt_id, user)
    if attempt.status != "active":
        raise HTTPException(409, "This attempt is already submitted.")
    if not attempt.plans:
        raise HTTPException(409, "Save your solution plan before running code.")
    result = await execute(payload.language, payload.source_code, payload.stdin)
    submission = Submission(attempt_id=attempt_id, language=payload.language, source_code=payload.source_code, status=result["status"], stdout=result["stdout"], stderr=result["stderr"], execution_ms=result["execution_ms"], passed=result["passed"])
    db.add(submission)
    db.commit()
    return {"submission_id": submission.id, **result}


@app.post("/api/v1/attempts/{attempt_id}/submissions")
async def submit_code(attempt_id: str, payload: CodeInput, db: Session = Depends(get_db), user: User = Depends(current_user)):
    attempt = owned_attempt(db, attempt_id, user)
    if attempt.status != "active":
        raise HTTPException(409, "This attempt is already submitted.")
    question = db.get(Question, attempt.question_id)
    if not db.scalar(select(SolutionPlan.id).where(SolutionPlan.attempt_id == attempt_id)):
        raise HTTPException(409, "Save your solution plan before submitting code.")
    if not question.test_cases:
        raise HTTPException(409, "This question has no maintained scoring test cases; request submission tests from its author.")
    runs = []
    for case in question.test_cases:
        runs.append(await execute(payload.language, payload.source_code, str(case["input"])))
        if runs[-1]["status"] != "accepted" or runs[-1]["stdout"].strip() != str(case["output"]).strip():
            break
    passed = len(runs) == len(question.test_cases) and all(run["status"] == "accepted" and run["stdout"].strip() == str(case["output"]).strip() for run, case in zip(runs, question.test_cases))
    final = Submission(attempt_id=attempt_id, language=payload.language, source_code=payload.source_code, status="accepted" if passed else (runs[-1]["status"] if runs[-1]["status"] != "accepted" else "wrong_answer"), stdout=runs[-1]["stdout"], stderr=runs[-1]["stderr"], execution_ms=sum(r.get("execution_ms") or 0 for r in runs), passed=passed, is_final=True)
    db.add(final)
    attempt.status = "submitted"
    db.commit()
    deductions = [event.points_deducted for event in db.scalars(select(ScoreEvent).where(ScoreEvent.attempt_id == attempt_id)).all()]
    return {"submission_id": final.id, "passed": passed, "status": final.status, "tests_passed": sum(1 for run, case in zip(runs, question.test_cases) if run["status"] == "accepted" and run["stdout"].strip() == str(case["output"]).strip()), "tests_total": len(question.test_cases), "score": score(question.max_score, deductions, passed), "deductions": deductions, "stdout": final.stdout, "stderr": final.stderr}


@app.post("/api/v1/attempts/{attempt_id}/hints", status_code=201)
async def request_hint(attempt_id: str, payload: HintInput, idempotency_key: str = Header(alias="Idempotency-Key", min_length=8, max_length=128), db: Session = Depends(get_db), user: User = Depends(current_user)):
    attempt = owned_attempt(db, attempt_id, user)
    if attempt.mode == "independent":
        raise HTTPException(403, "AI hints are disabled for independent practice.")
    if attempt.status != "active":
        raise HTTPException(409, "This attempt is already submitted.")
    existing = db.scalar(select(HintEvent).where(HintEvent.idempotency_key == idempotency_key))
    if existing:
        if existing.attempt_id != attempt_id:
            raise HTTPException(409, "This idempotency key was already used for another attempt.")
        ledger = db.scalar(select(ScoreEvent).where(ScoreEvent.hint_id == existing.id))
        return {"hint_id": existing.id, "category": existing.category, "hint": existing.hint_text, "level": existing.level, "deduction": ledger.points_deducted if ledger else 0, "replayed": True}
    question = db.get(Question, attempt.question_id)
    latest = db.scalar(select(Submission).where(Submission.attempt_id == attempt_id).order_by(Submission.created_at.desc()))
    code = latest.source_code if latest else ""
    history = [h.hint_text for h in db.scalars(select(HintEvent).where(HintEvent.attempt_id == attempt_id).order_by(HintEvent.created_at)).all()]
    data = await create_hint(question=question.statement, code=code, level=payload.level, history=history)
    meaningful_inefficiency = bool(data.get("complexity_only") and float(data.get("confidence", 0)) >= 0.8)
    if data.get("complexity_only") and not complexity_hint_eligible(correctness_verified=bool(latest and latest.is_final and latest.passed), has_meaningful_inefficiency=meaningful_inefficiency, target_known=bool(question.constraints)):
        data["category"] = "ALGORITHM"
        data["complexity_only"] = False
    hint = HintEvent(attempt_id=attempt_id, category=data["category"], hint_text=data["hint"], level=data["level"], charged=attempt.mode == "assessment", idempotency_key=idempotency_key)
    db.add(hint)
    db.flush()
    deduction = DEDUCTIONS[data["category"]] if attempt.mode == "assessment" else 0
    if deduction:
        db.add(ScoreEvent(attempt_id=attempt_id, hint_id=hint.id, category=data["category"], points_deducted=deduction))
    db.commit()
    return {**data, "hint_id": hint.id, "deduction": deduction}


@app.get("/api/v1/attempts/{attempt_id}/history")
def attempt_history(attempt_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    attempt = owned_attempt(db, attempt_id, user)
    q = db.get(Question, attempt.question_id)
    submissions = db.scalars(select(Submission).where(Submission.attempt_id == attempt_id).order_by(Submission.created_at)).all()
    hints = db.scalars(select(HintEvent).where(HintEvent.attempt_id == attempt_id).order_by(HintEvent.created_at)).all()
    final = next((s for s in reversed(submissions) if s.is_final), None)
    deductions = [e.points_deducted for e in db.scalars(select(ScoreEvent).where(ScoreEvent.attempt_id == attempt_id)).all()]
    return {"attempt_id": attempt.id, "question": question_json(q), "status": attempt.status, "score": score(q.max_score, deductions, final.passed if final else None), "submissions": [{"id": s.id, "status": s.status, "passed": s.passed, "is_final": s.is_final, "execution_ms": s.execution_ms, "created_at": s.created_at} for s in submissions], "hints": [{"category": h.category, "hint": h.hint_text, "deduction": DEDUCTIONS[h.category] if h.charged else 0} for h in hints]}


@app.get("/api/v1/users/me/progress")
def progress(db: Session = Depends(get_db), user: User = Depends(current_user)):
    attempts = db.scalars(select(Attempt).where(Attempt.user_id == user.id)).all()
    submissions = [s for a in attempts for s in db.scalars(select(Submission).where(Submission.attempt_id == a.id, Submission.is_final.is_(True))).all()]
    completed = [s for s in submissions if s.passed is not None]
    return {"attempts": len(attempts), "completed": len(completed), "passed": sum(1 for s in completed if s.passed), "topics": sorted({db.get(Question, a.question_id).topic for a in attempts if db.get(Question, a.question_id)})}


@app.get("/api/v1/users/me/recommendations")
def recommendations(db: Session = Depends(get_db), user: User = Depends(current_user)):
    attempts = db.scalars(select(Attempt).where(Attempt.user_id == user.id)).all()
    totals: dict[str, list[int]] = {}
    for attempt in attempts:
        final = db.scalar(select(Submission).where(Submission.attempt_id == attempt.id, Submission.is_final.is_(True)).order_by(Submission.created_at.desc()))
        topic = db.get(Question, attempt.question_id).topic
        totals.setdefault(topic, []).append(1 if final and final.passed else 0)
    weak = sorted(((topic, sum(results), len(results)) for topic, results in totals.items() if len(results) >= 2 and sum(results) < len(results)), key=lambda row: row[1] / row[2])
    return [{"topic": topic, "reason": f"You passed {passed} of {count} recent attempts on this topic. Try another practice question to strengthen it.", "confidence": "moderate"} for topic, passed, count in weak[:3]]


@app.post("/api/v1/groups/{group_id}/assessments", status_code=201)
def create_assessment(group_id: str, payload: AssessmentCreate, db: Session = Depends(get_db), user: User = Depends(current_user)):
    require_group_admin(db, group_id, user)
    questions = [db.get(Question, qid) for qid in payload.question_ids]
    if any(not q or q.visibility != "public" for q in questions):
        raise HTTPException(422, "Every assessment question must exist and be available.")
    start = payload.starts_at
    if start and start.tzinfo is None:
        raise HTTPException(422, "Assessment start time must include a timezone.")
    if start and start < datetime.now(timezone.utc):
        raise HTTPException(422, "Assessment start time must be in the future.")
    assessment = Assessment(group_id=group_id, created_by=user.id, title=payload.title, question_ids=payload.question_ids, duration_minutes=payload.duration_minutes, starts_at=start, ai_hints_enabled=payload.ai_hints_enabled, status="scheduled" if start else "draft")
    db.add(assessment)
    db.commit()
    return {"id": assessment.id, "title": assessment.title, "status": assessment.status, "question_count": len(assessment.question_ids), "duration_minutes": assessment.duration_minutes, "ai_hints_enabled": assessment.ai_hints_enabled}


@app.get("/api/v1/groups/{group_id}/reports")
def group_report(group_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    require_group_admin(db, group_id, user)
    assessments = db.scalars(select(Assessment).where(Assessment.group_id == group_id)).all()
    return {"assessment_count": len(assessments), "members": len(db.scalars(select(GroupMember).where(GroupMember.group_id == group_id)).all()), "assessments": [{"id": a.id, "title": a.title, "status": a.status, "question_count": len(a.question_ids)} for a in assessments]}

