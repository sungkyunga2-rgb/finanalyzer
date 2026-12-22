from sqlalchemy import Boolean, Column, Integer, BigInteger, String, DateTime, Date, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id            = Column(Integer, primary_key=True, index=True)
    email         = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    token         = Column(String, unique=True, index=True)
    credits       = Column(Integer, default=0)
    company_name  = Column(String, default="")
    rep_name      = Column(String, default="")
    nickname      = Column(String, default="")
    phone         = Column(String, default="")
    business_number = Column(String, default="")
    terms_agreed_at = Column(DateTime, nullable=True)
    marketing_agreed_at = Column(DateTime, nullable=True)
    brand_name = Column(String, default="")      # Pro — 리포트에 함께 표시할 사무실 이름
    quota_adj = Column(Integer, default=0)        # 관리자가 조정한 이번 달 분석 횟수 (+면 더 쓸 수 있음)
    quota_adj_month = Column(String, default="")  # 조정이 적용되는 달 "YYYY-MM" (한국 시간) — 달이 바뀌면 자동 무효
    brand_logo = Column(Text, default="")        # Pro — 사무실 로고 (data:image/… 작은 이미지)   # 정책자금·지원금 일정 안내 수신 동의(선택) — 없으면 미동의
    created_at    = Column(DateTime, default=datetime.utcnow)

class Payment(Base):
    __tablename__ = "payments"
    id          = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer, ForeignKey("users.id"))
    order_id    = Column(String, unique=True)
    payment_key = Column(String)
    amount      = Column(Integer)
    credits     = Column(Integer)
    package_id  = Column(String)
    created_at  = Column(DateTime, default=datetime.utcnow)
    cancelled_amount = Column(Integer, default=0)        # 환불(취소)된 누적 금액
    cancelled_at     = Column(DateTime, nullable=True)   # 마지막 취소 시각

class AnalysisLog(Base):
    __tablename__ = "analysis_logs"
    id           = Column(Integer, primary_key=True, index=True)
    user_id      = Column(Integer, ForeignKey("users.id"))
    credits_used = Column(Integer)
    created_at   = Column(DateTime, default=datetime.utcnow)

class RefundRequest(Base):
    __tablename__ = "refund_requests"
    id           = Column(Integer, primary_key=True, index=True)
    user_id      = Column(Integer, ForeignKey("users.id"))
    reason       = Column(String, default="")
    status       = Column(String, default="pending")  # pending / processed / rejected
    admin_note   = Column(String, default="")
    created_at   = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)
    order_id         = Column(String, default="")   # 실제 취소한 결제건
    refunded_amount  = Column(Integer, default=0)   # 실제 환불한 금액
    credits_deducted = Column(Integer, default=0)   # 회수한 크레딧

class CommunityPost(Base):
    __tablename__ = "community_posts"
    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id"))
    title      = Column(String, nullable=False)
    content    = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=True)

class CommunityComment(Base):
    __tablename__ = "community_comments"
    id         = Column(Integer, primary_key=True, index=True)
    post_id    = Column(Integer, ForeignKey("community_posts.id"))
    user_id    = Column(Integer, ForeignKey("users.id"))
    content    = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=True)


class AnalysisHistory(Base):
    """분석 이력 — 사용자가 지난 분석 결과를 다시 보고 리포트를 출력할 수 있도록 저장"""
    __tablename__ = "analysis_histories"
    id              = Column(Integer, primary_key=True, index=True)
    user_id         = Column(Integer, ForeignKey("users.id"), index=True)
    company_name    = Column(String, default="")
    rep_name        = Column(String, default="")
    business_number = Column(String, default="")
    source_type     = Column(String, default="image")   # image(재무제표 이미지 분석) / manual(직접 입력)
    revenue         = Column(BigInteger, nullable=True)  # 매출액 (목록에 표시)
    stability_grade = Column(String, default="")         # 사업 안정성 종합등급 (예: "A (우수)")
    stability_score = Column(Integer, nullable=True)     # 취득 점수
    stability_max   = Column(Integer, nullable=True)     # 만점 (산정불가 항목이 있으면 100 미만)
    data_json       = Column(Text, default="")           # 분석 결과 전체 JSON (리포트 재출력용)
    created_at      = Column(DateTime, default=datetime.utcnow)
    printed_at      = Column(DateTime, nullable=True)    # PDF(리포트) 출력 완료 시각 — null이면 아직 출력 전


class PromoCode(Base):
    """프로모션(할인) 코드 — 관리자 화면에서 생성·수정"""
    __tablename__ = "promo_codes"
    id               = Column(Integer, primary_key=True, index=True)
    code             = Column(String, unique=True, index=True, nullable=False)  # 항상 대문자로 저장
    discount_percent = Column(Integer, default=0)      # 할인율 (1~100)
    packages         = Column(String, default="")      # "" 이면 전체 이용권, 아니면 "single,mega" 형태
    valid_from       = Column(DateTime, nullable=True) # 비우면 즉시 시작
    valid_until      = Column(DateTime, nullable=True) # 비우면 무기한
    max_uses         = Column(Integer, nullable=True)  # 전체 사용 가능 횟수 (비우면 무제한)
    used_count       = Column(Integer, default=0)
    once_per_user    = Column(Integer, default=1)      # 1이면 한 계정당 1회만
    enabled          = Column(Integer, default=1)      # 0이면 사용 중단
    memo             = Column(String, default="")
    created_at       = Column(DateTime, default=datetime.utcnow)


class PromoUse(Base):
    """프로모션 코드 사용 내역"""
    __tablename__ = "promo_uses"
    id               = Column(Integer, primary_key=True, index=True)
    promo_id         = Column(Integer, ForeignKey("promo_codes.id"), index=True)
    user_id          = Column(Integer, ForeignKey("users.id"), index=True)
    code             = Column(String, default="")
    package_id       = Column(String, default="")
    order_id         = Column(String, default="")
    discount_percent = Column(Integer, default=0)
    original_price   = Column(Integer, default=0)
    paid_price       = Column(Integer, default=0)
    created_at       = Column(DateTime, default=datetime.utcnow)


class SiteVisit(Base):
    """방문 기록 — 홈페이지 트래픽 집계용.
    개인정보를 남기지 않기 위해 IP는 저장하지 않고, 브라우저가 만든 임의의 방문자 식별자만 사용한다."""
    __tablename__ = "site_visits"
    id          = Column(Integer, primary_key=True, index=True)
    visitor_id  = Column(String, index=True, default="")   # 브라우저에 저장된 임의 문자열 (순방문자 집계용)
    path        = Column(String, default="")               # 어떤 화면을 봤는지
    source      = Column(String, default="", index=True)   # 유입경로 (kakao, blog, naver, direct ...)
    referrer    = Column(String, default="")               # 유입 도메인
    promo_code  = Column(String, default="")               # 할인 링크로 들어온 경우
    device      = Column(String, default="")               # mobile / pc
    is_member   = Column(Integer, default=0)               # 로그인 상태로 방문했는지
    created_at  = Column(DateTime, default=datetime.utcnow, index=True)


class Team(Base):
    """팀(구독 단위) — 대표(owner) 1명이 요금제를 갖고, 요금제별 사용자 수 한도까지 팀원을 둘 수 있다.
    요금제는 현재 관리자 화면에서 지정하며, 구독 결제가 붙으면 같은 값을 결제 결과로 갱신한다."""
    __tablename__ = "teams"
    id              = Column(Integer, primary_key=True, index=True)
    owner_id        = Column(Integer, ForeignKey("users.id"), unique=True, index=True)
    plan            = Column(String, default="")      # starter / standard / pro / "" (요금제 없음)
    plan_updated_at = Column(DateTime, nullable=True)
    plan_expires_at = Column(DateTime, nullable=True)   # 관리자가 지정한 요금제의 만료 시각(UTC). None = 만료 없음 (결제 구독은 항상 None)
    basic_biz_set_at = Column(DateTime, nullable=True)  # Basic 사업자를 정하거나 바꾼 시각 — 회원이 직접 바꾸는 건 30일에 한 번
    basic_biz       = Column(String, default="")        # Basic 요금제 — 분석할 수 있는 사업자번호(숫자 10자리). 처음 분석한 번호로 고정
    plan_cancel_at   = Column(DateTime, nullable=True)  # 관리자 지정 요금제를 회원이 해지 예약한 시각 (None = 해지 예약 없음)
    plan_cancel_auto = Column(Boolean, default=False)   # 해지 때 기간이 없어 종료일을 새로 정했으면 True (해지 취소 시 기간 없음으로 되돌림)
    created_at      = Column(DateTime, default=datetime.utcnow)


class TeamMember(Base):
    """팀 구성원 — 대표 본인도 role='owner'로 1석을 차지한다. 한 회원은 하나의 팀에만 속할 수 있다."""
    __tablename__ = "team_members"
    id        = Column(Integer, primary_key=True, index=True)
    team_id   = Column(Integer, ForeignKey("teams.id"), index=True)
    user_id   = Column(Integer, ForeignKey("users.id"), unique=True, index=True)
    role      = Column(String, default="member")      # owner / member
    joined_at = Column(DateTime, default=datetime.utcnow)


class TeamInvite(Base):
    """팀 초대 — 이메일로 보내며, 수락 전까지도 1석을 미리 차지한다(한도 초과 초대 방지)."""
    __tablename__ = "team_invites"
    id         = Column(Integer, primary_key=True, index=True)
    team_id    = Column(Integer, ForeignKey("teams.id"), index=True)
    email      = Column(String, index=True, nullable=False)   # 소문자로 저장
    invited_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)


class Subscription(Base):
    """구독(정기결제) — 팀 대표 1명당 1개. 빌링키로 매월 자동 결제한다.
    status: active(이용중) / cancel_scheduled(해지 예약 — 이용기간 종료일까지 사용) /
            past_due(갱신 결제 실패 — 재시도 중, 유예기간 동안은 계속 사용 가능) / cancelled(종료)"""
    __tablename__ = "subscriptions"
    id                  = Column(Integer, primary_key=True, index=True)
    user_id             = Column(Integer, ForeignKey("users.id"), unique=True, index=True)   # 결제하는 사람 = 팀 대표
    plan                = Column(String, default="")        # starter / standard / pro
    status              = Column(String, default="active")
    billing_key         = Column(String, default="")        # 포트원 빌링키 (카드 등록 정보 — 외부에 노출 금지)
    amount              = Column(Integer, default=0)        # 결제 1회 금액 (월간 = 월 요금, 연간 = 1년치)
    cycle               = Column(String, default="month")   # month(월간) / year(연간)
    next_cycle          = Column(String, default="")        # 다음 결제일부터 바꿀 주기 (month/quarter, "" = 그대로)
    anchor_day          = Column(Integer, default=1)        # 매월 결제일(처음 결제한 날의 '일')
    period_start        = Column(DateTime, nullable=True)   # 현재 이용기간 시작 (UTC)
    period_end          = Column(DateTime, nullable=True)   # 현재 이용기간 끝 = 다음 결제 시각 (UTC)
    next_payment_id     = Column(String, default="")        # 포트원에 예약해 둔 다음 결제의 paymentId ("" 이면 예약 없음)
    last_payment_id     = Column(String, default="")
    fail_count          = Column(Integer, default=0)        # 갱신 결제 연속 실패 횟수
    last_failed_at      = Column(DateTime, nullable=True)
    last_check_at       = Column(DateTime, nullable=True)   # 갱신 확인을 마지막으로 시도한 시각 (과도한 조회 방지)
    cancel_requested_at = Column(DateTime, nullable=True)
    created_at          = Column(DateTime, default=datetime.utcnow)


class CertRelay(Base):
    """공동인증서 PC → 휴대폰 전달용 임시 보관 (브라우저에서 암호화된 채로만 저장, 3분 뒤/수령 즉시 삭제)"""
    __tablename__ = "cert_relays"
    rid = Column(String(64), primary_key=True)          # 12자리 번호의 해시 (번호 자체는 서버가 모름)
    user_id = Column(Integer, index=True, nullable=False)
    blob = Column(Text, nullable=True)
    expires_at = Column(DateTime, nullable=False)


class CodefJob(Base):
    """홈택스 서류 조회 작업 (인증 후 서버에서 이어서 조회, 화면은 진행 상황만 확인)"""
    __tablename__ = "codef_jobs"
    id = Column(String(32), primary_key=True)
    user_id = Column(Integer, index=True, nullable=False)
    status = Column(String(16), default="running")      # running / done / error
    result = Column(Text, nullable=True)                # JSON
    created_at = Column(DateTime, default=datetime.utcnow)


class AppSetting(Base):
    """서버 설정값 보관 (웹푸시 VAPID 키처럼 한 번 만들어 계속 쓰는 값)"""
    __tablename__ = "app_settings"
    key = Column(String(64), primary_key=True)
    value = Column(Text, nullable=True)


class PushSubscription(Base):
    """웹푸시(브라우저 알림) 구독 — 기기·브라우저마다 1개"""
    __tablename__ = "push_subscriptions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    endpoint = Column(Text, nullable=False)
    p256dh = Column(String(256), default="")
    auth = Column(String(128), default="")
    created_at = Column(DateTime, default=datetime.utcnow)


class FundAlert(Base):
    """재신청 가능 시점 알림 — 회원이 '알림 받기'를 누른 업체만 저장. 알림을 보내거나 해지하면 삭제"""
    __tablename__ = "fund_alerts"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    business_number = Column(String(16), default="")
    company_name = Column(String(128), default="")
    org_key = Column(String(16), default="")            # jaedan / sojin
    due_on = Column(Date, nullable=False)               # 이 날부터 다시 신청 가능 (한국 날짜)
    sent_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class DailyStat(Base):
    """운영 지표 — 날짜(KST)·종류별 건수 (원클릭 시작·완료, 예상한도 확인, 상담 신청, 하이픈 호출 수 등). 개인정보 없음"""
    __tablename__ = "daily_stats"
    id   = Column(Integer, primary_key=True, index=True)
    day  = Column(String(10), index=True)        # "2026-12-01"
    kind = Column(String(32), index=True)
    n    = Column(Integer, default=0)


class WatchBiz(Base):
    """구독 회원이 분석한 업체 — 맞춤 공고 알림·분기 재점검 안내용 (주민번호·인증 정보 없음, 회원이 지우면 삭제)"""
    __tablename__ = "watch_biz"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    business_number = Column(String(16), default="")
    company_name = Column(String(128), default="")
    biz_type = Column(String(16), default="")           # corp / personal
    location = Column(String(16), default="")           # 시·도 (서울, 경기 …)
    founded = Column(String(10), default="")            # 창업년월 YYYY-MM
    industry = Column(String(200), default="")          # 업태·종목 (맞춤 공고 업종 비교용)
    grant_checked_at = Column(DateTime, nullable=True)  # 이 시각 이후 올라온 공고만 알림
    recheck_key = Column(String(16), default="")        # 마지막으로 재점검 안내한 신고 시기 (예: 2026-07)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)



class LoginSession(Base):
    """로그인한 기기(브라우저·앱)마다 하나 — 마지막 사용 후 웹 30일 / 설치한 앱 90일이 지나면 만료"""
    __tablename__ = "login_sessions"
    id           = Column(Integer, primary_key=True, index=True)
    user_id      = Column(Integer, index=True)
    token        = Column(String, unique=True, index=True)
    is_app       = Column(Boolean, default=False)
    created_at   = Column(DateTime, default=datetime.utcnow)
    last_used_at = Column(DateTime, default=datetime.utcnow)
