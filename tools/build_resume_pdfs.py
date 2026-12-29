from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from typing import Iterable, Sequence

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUTPUT_DIR = os.path.join(ROOT, "output", "pdf")
FONT_PATHS = (
    "/Library/Fonts/Arial Unicode.ttf",
    "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    os.environ.get("PDF_FONT_PATH", ""),
)
FONT_PATH = next(path for path in FONT_PATHS if path and os.path.exists(path))
FONT = "ResumeSans"
pdfmetrics.registerFont(TTFont(FONT, FONT_PATH))


INK = colors.HexColor("#17211D")
MUTED = colors.HexColor("#5D6C64")
ACCENT = colors.HexColor("#176B4D")
CORAL = colors.HexColor("#D95F45")
BLUE = colors.HexColor("#2F5FA7")
LINE = colors.HexColor("#D9E1DC")
SOFT = colors.HexColor("#F3F7F5")

WEBSITE_LINK = "jinwonlee.github.io"

# Spacing added per unit of a page's spacing factor (points).
SECTION_GAP = 10.0
ITEM_GAP = 6.0
LINE_GAP = 1.5
MAX_SPACING = 2.6
GAP_SPACING_LIMIT = 2.0
TARGET_FREE_SPACE = 6.0


@dataclass(frozen=True)
class Experience:
    company: str
    role: str
    period: str
    location: str
    bullets: Sequence[str]


@dataclass(frozen=True)
class Project:
    title: str
    description: str
    link: str = ""


@dataclass(frozen=True)
class ResumeVariant:
    filename: str
    root_filename: str
    language: str
    professional_title: str
    summary: Sequence[str]
    evidence: Sequence[str]
    skills: Sequence[tuple[str, str]]
    experiences: Sequence[Experience]
    projects: Sequence[Project]
    profile_link: str = "github.com/JINwonLEE"


class ResumeDocument:
    def __init__(
        self,
        path: str,
        language: str,
        title: str,
        spacing: dict[int, float] | None = None,
        profile_link: str = "github.com/JINwonLEE",
    ):
        self.path = path
        # Per-page spacing factor chosen by build_resume so each page's free
        # space is spread between sections, entries and lines instead of
        # collecting at the bottom of the page.
        self.spacing = spacing or {}
        self.free_space: dict[int, float] = {}
        self.language = language
        self.title = title
        self.profile_link = profile_link
        self.canvas = canvas.Canvas(path, pagesize=A4)
        self.width, self.height = A4
        self.left = 16 * mm
        self.right = 16 * mm
        self.top = 14 * mm
        self.bottom = 13 * mm
        self.y = self.height - self.top
        self.page = 1
        self.sections_on_page = 0

    @property
    def usable_width(self) -> float:
        return self.width - self.left - self.right

    def text_width(self, text: str, size: float) -> float:
        return pdfmetrics.stringWidth(text, FONT, size)

    def wrap(self, text: str, size: float, width: float) -> list[str]:
        words = text.split(" ")
        lines: list[str] = []
        current = ""
        for word in words:
            trial = word if not current else f"{current} {word}"
            if self.text_width(trial, size) <= width:
                current = trial
                continue
            if current:
                lines.append(current)
            current = word
        if current:
            lines.append(current)
        return lines

    @staticmethod
    def split_bold(text: str) -> tuple[str, str]:
        """Split a leading **bold** prefix from the rest of a bullet."""
        if text.startswith("**"):
            end = text.index("**", 2)
            return text[2:end], text[end + 2:]
        return "", text

    @classmethod
    def plain(cls, text: str) -> str:
        bold, rest = cls.split_bold(text)
        return bold + rest

    def draw_bold(self, x: float, y: float, text: str, size: float) -> None:
        # Arial Unicode and most CJK fonts ship without a bold face, so bold is
        # drawn as filled and stroked text.
        self.canvas.saveState()
        self.canvas.setStrokeColor(INK)
        self.canvas.setLineWidth(size * 0.035)
        obj = self.canvas.beginText(x, y)
        obj.setFont(FONT, size)
        obj.setTextRenderMode(2)
        obj.textOut(text)
        self.canvas.drawText(obj)
        self.canvas.restoreState()

    def ensure(self, height: float) -> None:
        if self.y - height < self.bottom:
            self.new_page()

    def draw_rule(self, y: float, color=LINE, width: float = 0.6) -> None:
        self.canvas.setStrokeColor(color)
        self.canvas.setLineWidth(width)
        self.canvas.line(self.left, y, self.width - self.right, y)

    def footer(self) -> None:
        self.canvas.setFillColor(MUTED)
        self.canvas.setFont(FONT, 6.8)
        updated = "Updated Dec. 2026" if self.language == "en" else "2026.12 업데이트"
        self.canvas.drawString(self.left, 7.2 * mm, updated)
        self.canvas.drawRightString(
            self.width - self.right,
            7.2 * mm,
            f"Jinwon Lee  |  {self.page}" if self.language == "en" else f"이진원  |  {self.page}",
        )

    def extra(self, unit: float) -> float:
        factor = self.spacing.get(self.page, 0.0)
        if unit != LINE_GAP:
            # Section and entry gaps stop growing first; beyond that only
            # line spacing opens up, so a sparse page does not look scattered.
            factor = min(factor, GAP_SPACING_LIMIT)
        return unit * factor

    def item_gap(self) -> None:
        self.y -= self.extra(ITEM_GAP)

    def new_page(self) -> None:
        self.free_space[self.page] = self.y - self.bottom
        self.footer()
        self.canvas.showPage()
        self.page += 1
        self.sections_on_page = 0
        self.y = self.height - self.top
        self.canvas.setFillColor(INK)
        self.canvas.setFont(FONT, 9.2)
        name = "JINWON LEE" if self.language == "en" else "이진원"
        self.canvas.drawString(self.left, self.y, name)
        self.canvas.setFillColor(MUTED)
        self.canvas.setFont(FONT, 7.4)
        self.canvas.drawRightString(self.width - self.right, self.y, self.title)
        self.y -= 9
        self.draw_rule(self.y, ACCENT, 1.1)
        self.y -= 13

    def header(self) -> None:
        name = "Jinwon Lee" if self.language == "en" else "이진원"
        contact = (
            "Seoul, South Korea  |  +82 10-2422-1429  |  dlwlsdnjsehs1993@gmail.com"
            if self.language == "en"
            else "서울, 대한민국  |  +82 10-2422-1429  |  dlwlsdnjsehs1993@gmail.com"
        )
        links = f"{self.profile_link}  |  linkedin.com/in/jwl1993"

        self.canvas.setFillColor(ACCENT)
        self.canvas.rect(self.left, self.y - 38, 3.2, 40, fill=1, stroke=0)
        self.canvas.setFillColor(INK)
        self.canvas.setFont(FONT, 25)
        self.canvas.drawString(self.left + 10, self.y - 6, name)
        self.canvas.setFillColor(ACCENT)
        self.canvas.setFont(FONT, 10.4)
        self.canvas.drawString(self.left + 11, self.y - 23, self.title)
        self.canvas.setFillColor(MUTED)
        self.canvas.setFont(FONT, 7.4)
        self.canvas.drawRightString(self.width - self.right, self.y - 7, contact)
        self.canvas.drawRightString(self.width - self.right, self.y - 20, links)
        if self.profile_link == WEBSITE_LINK:
            x = self.width - self.right - self.text_width(links, 7.4)
            end = x + self.text_width(self.profile_link, 7.4)
            self.canvas.linkURL(f"https://{WEBSITE_LINK}", (x, self.y - 22, end, self.y - 13), relative=0)
        self.y -= 49
        self.draw_rule(self.y, ACCENT, 1.2)
        self.y -= 9

    def section(self, title: str) -> None:
        gap = self.extra(SECTION_GAP) if self.sections_on_page else 0.0
        self.ensure(22 + gap)
        if self.sections_on_page:
            self.y -= self.extra(SECTION_GAP)
        self.sections_on_page += 1
        self.y -= 4
        self.canvas.setFillColor(ACCENT)
        self.canvas.setFont(FONT, 8.6)
        label = title.upper() if self.language == "en" else title
        self.canvas.drawString(self.left, self.y, label)
        start = self.left + self.text_width(label, 8.6) + 8
        self.canvas.setStrokeColor(LINE)
        self.canvas.setLineWidth(0.6)
        self.canvas.line(start, self.y + 2, self.width - self.right, self.y + 2)
        self.y -= 12

    def paragraph(self, text: str, size: float = 8.45, leading: float = 12.0) -> None:
        leading += self.extra(LINE_GAP)
        lines = self.wrap(text, size, self.usable_width)
        self.ensure(len(lines) * leading + 2)
        self.canvas.setFillColor(INK)
        self.canvas.setFont(FONT, size)
        for line in lines:
            self.canvas.drawString(self.left, self.y, line)
            self.y -= leading
        self.y -= 2

    def bullets(
        self,
        items: Iterable[str],
        size: float = 8.0,
        leading: float = 11.0,
        x: float | None = None,
        width: float | None = None,
        gap: float = 1.5,
    ) -> None:
        x = self.left if x is None else x
        width = self.usable_width if width is None else width
        leading += self.extra(LINE_GAP)
        indent = 10
        for item in items:
            bold, _ = self.split_bold(item)
            item = self.plain(item)
            lines = self.wrap(item, size, width - indent)
            self.ensure(len(lines) * leading + gap)
            self.canvas.setFillColor(CORAL)
            self.canvas.setFont(FONT, size)
            self.canvas.drawString(x, self.y, "-")
            self.canvas.setFillColor(INK)
            for index, line in enumerate(lines):
                if index == 0 and bold and line.startswith(bold):
                    self.draw_bold(x + indent, self.y, bold, size)
                    self.canvas.setFont(FONT, size)
                    self.canvas.drawString(x + indent + self.text_width(bold, size), self.y, line[len(bold):])
                else:
                    self.canvas.drawString(x + indent, self.y, line)
                self.y -= leading
            self.y -= gap

    def evidence(self, items: Sequence[str]) -> None:
        gutter = 9
        column_width = (self.usable_width - gutter * 2) / 3
        wrapped = [self.wrap(item, 7.3, column_width - 12) for item in items]
        box_height = max(len(lines) for lines in wrapped) * 9.5 + 18
        self.ensure(box_height + 4)
        top = self.y
        for index, lines in enumerate(wrapped):
            x = self.left + index * (column_width + gutter)
            self.canvas.setFillColor(SOFT)
            self.canvas.rect(x, top - box_height, column_width, box_height, fill=1, stroke=0)
            self.canvas.setFillColor((ACCENT, BLUE, CORAL)[index])
            self.canvas.rect(x, top - 3, column_width, 3, fill=1, stroke=0)
            self.canvas.setFont(FONT, 7.3)
            self.canvas.setFillColor(INK)
            yy = top - 15
            for line in lines:
                self.canvas.drawString(x + 6, yy, line)
                yy -= 9.5
        self.y -= box_height + 5

    def skill_rows(self, rows: Sequence[tuple[str, str]]) -> None:
        label_width = 37 * mm
        for label, detail in rows:
            lines = self.wrap(detail, 7.75, self.usable_width - label_width - 8)
            row_leading = 10.7 + self.extra(LINE_GAP)
            height = max(12.5, len(lines) * row_leading) + self.extra(ITEM_GAP) / 2
            self.ensure(height + 2)
            self.canvas.setFillColor(ACCENT)
            self.canvas.setFont(FONT, 7.75)
            self.canvas.drawString(self.left, self.y, label)
            self.canvas.setFillColor(INK)
            yy = self.y
            for line in lines:
                self.canvas.drawString(self.left + label_width, yy, line)
                yy -= row_leading
            self.y -= height

    def experience(self, experience: Experience) -> None:
        bullet_lines = sum(
            len(self.wrap(self.plain(bullet), 8.0, self.usable_width - 20))
            for bullet in experience.bullets
        )
        self.ensure(28 + bullet_lines * 11.0)
        self.canvas.setFillColor(INK)
        self.canvas.setFont(FONT, 9.1)
        self.canvas.drawString(self.left, self.y, experience.company)
        self.canvas.setFillColor(MUTED)
        self.canvas.setFont(FONT, 7.2)
        self.canvas.drawRightString(self.width - self.right, self.y, experience.location)
        self.y -= 10.5
        self.canvas.setFillColor(ACCENT)
        self.canvas.setFont(FONT, 7.8)
        self.canvas.drawString(self.left, self.y, experience.role)
        self.canvas.setFillColor(MUTED)
        self.canvas.drawRightString(self.width - self.right, self.y, experience.period)
        self.y -= 11
        self.bullets(experience.bullets, x=self.left + 3, width=self.usable_width - 3)
        self.y -= 3
        self.item_gap()

    def project(self, project: Project) -> None:
        title_size = 8.2
        description_lines = self.wrap(project.description, 7.8, self.usable_width - 8)
        self.ensure(13 + len(description_lines) * 10.8)
        self.canvas.setFillColor(INK)
        self.canvas.setFont(FONT, title_size)
        self.canvas.drawString(self.left, self.y, project.title)
        if project.link:
            self.canvas.setFillColor(BLUE)
            self.canvas.setFont(FONT, 6.8)
            self.canvas.drawRightString(self.width - self.right, self.y, project.link)
        self.y -= 10.5
        self.canvas.setFillColor(MUTED)
        self.canvas.setFont(FONT, 7.8)
        for line in description_lines:
            self.canvas.drawString(self.left + 8, self.y, line)
            self.y -= 10.8
        self.y -= 4
        self.item_gap()

    def compact_item(self, title: str, meta: str, detail: str = "") -> None:
        self.ensure(25)
        self.canvas.setFillColor(INK)
        self.canvas.setFont(FONT, 8.4)
        self.canvas.drawString(self.left, self.y, title)
        self.canvas.setFillColor(MUTED)
        self.canvas.setFont(FONT, 7.0)
        self.canvas.drawRightString(self.width - self.right, self.y, meta)
        self.y -= 10
        if detail:
            self.canvas.setFillColor(MUTED)
            self.canvas.setFont(FONT, 7.55)
            for line in self.wrap(detail, 7.55, self.usable_width):
                self.canvas.drawString(self.left, self.y, line)
                self.y -= 10.2
        self.y -= 4
        self.item_gap()

    def save(self) -> None:
        self.free_space[self.page] = self.y - self.bottom
        self.footer()
        self.canvas.save()


def english_experiences() -> tuple[Experience, ...]:
    return (
        Experience(
            "Samsung Electronics, AX Development Group",
            "SRE / AI Platform Engineer",
            "Jan. 2026 - Present",
            "Seoul, South Korea",
            (
                "**AX Agent Platform (Jul. - Dec. 2026):** Designed and operated the internal AX Agent Platform on AWS EKS, adapting the agent runtime and deployment path to enterprise platform standards, and handled team member evaluations and hiring interviews; since handed over.",
                "Implemented self-service AX application delivery with automatic domain issuance, authorized-only access, and platform controls for authentication, authorization, security, and governance.",
                "Enabled AX applications to call the existing enterprise LLM Gateway API through platform-side client compatibility and runtime integration.",
                "**B2C generative AI service (Jan. - Jun. 2026):** Operated a Microsoft-collaborative service for five months, covering Korea and UK launch readiness, initial production operations, incident response, and stabilization.",
            ),
        ),
        Experience(
            "Samsung Research",
            "SRE / AI Platform Engineer",
            "Jul. 2024 - Dec. 2025",
            "Seoul, South Korea",
            (
                "**Company-wide AI chatbot (2025):** Handled operations and DevOps for one year for a chatbot serving 30,000 employees on internal Kubernetes clusters.",
                "Handled development, staging, and production releases tied to security requirements, with Docker, Kubernetes, GitHub Actions, ArgoCD, Helm, and Helmfile pipelines.",
                "Deployed Grafana, Prometheus, and OpenTelemetry observability for shared service visibility and operational diagnosis.",
                "**Galaxy Z Fold6 live interpretation (Jul. 2024 - Jan. 2025):** Tuned and improved the English-to-Korean translation model.",
            ),
        ),
        Experience(
            "Samsung Electronics, Network Division",
            "SRE & Software Engineer",
            "Jan. 2021 - Jun. 2024",
            "Seoul, South Korea",
            (
                "Designed and delivered containerized applications with Docker, Helm, Kubernetes Operators, and AWS services including EKS, ECS, Route 53, RDS, and IAM.",
                "Built and managed OpenShift, Kubernetes, and EKS environments for reliability, high availability, performance, and auto-scaling.",
                "Designed and developed a Bash-based one-click Kubernetes cluster provisioning system for cloud developers.",
                "**Data mirroring (Jun. 2021 - Jun. 2024):** Developed a Linux application that mirrors and forwards up to 130,000 packets per second under constrained system resources.",
            ),
        ),
        Experience(
            "TmaxOS & TmaxCloud",
            "Software & Platform Engineer",
            "Jan. 2019 - Dec. 2020",
            "Gyeonggi, South Korea",
            (
                "Built a Siri-like AI assistant on TmaxOS, covering model inference, data preprocessing, system integration, and asynchronous application flows.",
                "Designed and developed Kubernetes CI/CD and registry operators and deployed a private container image registry.",
            ),
        ),
    )


def korean_experiences() -> tuple[Experience, ...]:
    return (
        Experience(
            "삼성전자 AX Development Group",
            "SRE / AI 플랫폼 엔지니어",
            "2026.01 - 현재",
            "서울, 대한민국",
            (
                "**AX Agent Platform (2026.07~12):** AWS EKS 기반 사내 AX Agent Platform의 설계·운영을 담당하며 에이전트 런타임과 배포 경로를 사내 플랫폼 표준에 맞게 조정했고, 팀원 평가와 팀원 채용 면접 등 인사관리를 맡았습니다(현재 인계).",
                "도메인 자동 발급과 인가된 사용자 전용 접근을 포함한 AX App 셀프서비스 배포 흐름을 구현하고 인증·인가·보안·거버넌스 통제를 담당했습니다.",
                "AX App이 기존 사내 LLM Gateway API를 호출할 수 있도록 플랫폼 측 클라이언트 호환성과 런타임 연동을 제공했습니다.",
                "**B2C 생성형 AI 서비스 (2026.01~06):** Microsoft와 협업한 서비스의 운영을 5개월간 담당하며 한국·UK 출시 준비, 초기 운영, 장애 대응 및 안정화를 수행했습니다.",
            ),
        ),
        Experience(
            "Samsung Research",
            "SRE / AI 플랫폼 엔지니어",
            "2024.07 - 2025.12",
            "서울, 대한민국",
            (
                "**사내 AI 챗봇 (2025):** 30,000명의 임직원이 사용하는 사내 AI 챗봇의 운영·DevOps를 1년간 담당했습니다.",
                "개발·스테이징·프로덕션 릴리스를 보안 요구사항과 연결하고, Docker, Kubernetes, GitHub Actions, ArgoCD, Helm, Helmfile 기반 전달 파이프라인을 구축했습니다.",
                "Grafana, Prometheus, OpenTelemetry 관측 환경을 구축해 서비스 가시성과 운영 진단 체계를 강화했습니다.",
                "**갤럭시 Z Fold6 동시통역 (2024.07~2025.01):** 영한 번역 모델 튜닝 및 성능 개선을 담당했습니다.",
            ),
        ),
        Experience(
            "삼성전자 네트워크사업부",
            "SRE & 소프트웨어 엔지니어",
            "2021.01 - 2024.06",
            "서울, 대한민국",
            (
                "Docker, Helm, Kubernetes Operator와 AWS EKS, ECS, Route 53, RDS, IAM을 활용해 컨테이너 애플리케이션을 설계·전달했습니다.",
                "신뢰성·고가용성·성능·오토스케일링을 고려한 OpenShift, Kubernetes, EKS 환경을 구축·관리했습니다.",
                "Bash 기반 원클릭 Kubernetes 클러스터 프로비저닝 시스템을 설계·개발했습니다.",
                "**데이터 미러링 (2021.06~2024.06):** 제한된 시스템 리소스에서 초당 최대 130,000개 패킷을 미러링·전달하는 Linux 애플리케이션을 개발했습니다.",
            ),
        ),
        Experience(
            "TmaxOS & TmaxCloud",
            "소프트웨어 & 플랫폼 엔지니어",
            "2019.01 - 2020.12",
            "경기, 대한민국",
            (
                "TmaxOS 기반 Siri형 AI 어시스턴트의 모델 추론, 데이터 전처리, 시스템 연동 및 비동기 애플리케이션 흐름을 개발했습니다.",
                "Kubernetes CI/CD 및 레지스트리 Operator를 설계·개발하고 프라이빗 컨테이너 이미지 레지스트리를 배포했습니다.",
            ),
        ),
    )


CLUSTER_MONITORING_PROJECT = Project(
    "LLM-Assisted Cluster Monitoring | Personal project",
    "Built a monitoring system for internal clusters that detects errors, uses an LLM to analyze issues, and emails problem summaries, analysis, and suggested remediation steps.",
)

OFFERNOW_PROJECT = Project(
    "OfferNow | Personal project, Sep. 2026 - Present",
    "Building a CV-based job recommendation service for Korean IT roles: it turns PDF/DOCX CVs into evidence-linked profiles, collects official postings from 50+ companies while honoring robots.txt, and shows the CV evidence behind every match. Expo (web, iOS, Android), FastAPI, PostgreSQL with row-level security, and provider-neutral LLM calls with per-user limits and cost logging, deployed with Docker Compose and nginx.",
)

OFFERNOW_PROJECT_KO = Project(
    "오퍼나우 (OfferNow) | 개인 프로젝트, 2026.09 - 현재",
    "CV(PDF/DOCX)를 근거 기반 경력 프로필로 바꾸고, robots.txt를 지키며 50여 개 기업의 공식 채용 공고를 수집해 추천마다 공고 요건과 CV 근거를 함께 보여주는 IT 채용 추천 서비스를 만들고 있습니다. Expo(웹·iOS·Android), FastAPI, PostgreSQL 행 수준 보안(RLS), 사용자별 한도와 비용 기록을 갖춘 공급자 중립 LLM 연동, Docker Compose·nginx 배포.",
)


FOLD6_PROJECT = Project(
    "Galaxy Z Fold6 Live Interpretation | Samsung Research, Jul. 2024 - Jan. 2025",
    "Worked on tuning and performance improvement of the English-to-Korean translation model behind the live interpretation feature on the Galaxy Z Fold6.",
)

FOLD6_PROJECT_KO = Project(
    "갤럭시 Z Fold6 동시통역 영한 번역 모델 | Samsung Research, 2024.07 - 2025.01",
    "갤럭시 Z Fold6에 탑재된 동시통역 기능의 영어→한국어 번역 모델 튜닝과 성능 개선을 담당했습니다.",
)


CORE_PROJECTS_EN = (
    Project(
        "Internal AX Agent Platform | Samsung Electronics, Jul. - Dec. 2026",
        "Designed and operated the AX Agent Platform on AWS EKS with runtime adaptation, automatic domains, authorized-only access, and integration with an existing enterprise LLM Gateway API, including team member evaluations and hiring interviews.",
    ),
    Project(
        "B2C Generative AI Service, Korea & UK | Samsung Electronics, Jan. - Jun. 2026",
        "Operations for five months: Korea and UK launch readiness, initial production operations, incident response, and stabilization for a Microsoft-collaborative consumer AI service on Azure.",
    ),
    Project(
        "Company-wide AI Chatbot | Samsung Research, 2025",
        "Handled operations and DevOps for one year for an AI chatbot used by 30,000 employees, with development, staging, and production Kubernetes releases tied to security requirements and Grafana, Prometheus, and OpenTelemetry observability.",
    ),
    FOLD6_PROJECT,
    Project(
        "Data Mirroring (High-throughput Packet Mirroring) | Samsung Electronics Network Division, Jun. 2021 - Jun. 2024",
        "Developed a Linux application that mirrors and forwards up to 130,000 packets per second under constrained system resources.",
    ),
    Project(
        "Siri-like AI Assistant on TmaxOS | TmaxOS, 2019 - 2020",
        "Built model inference, data preprocessing, system integration, and asynchronous application flows for an OS-level AI assistant.",
    ),
)

CORE_PROJECTS_KO = (
    Project(
        "사내 AX Agent Platform | 삼성전자, 2026.07 - 12",
        "설계·운영을 담당하며 팀원 평가와 채용 면접도 맡았습니다. 런타임 조정, 도메인 자동 발급, 인가된 사용자 전용 접근 및 기존 사내 LLM Gateway API 연동을 제공하는 AX Agent Platform을 AWS EKS 기반으로 구축했습니다.",
    ),
    Project(
        "B2C 생성형 AI 서비스 한국·UK 출시 | 삼성전자, 2026.01 - 06",
        "Microsoft와 협업한 Azure 기반 소비자 AI 서비스의 운영을 5개월간 담당하며 한국·UK 출시 준비, 초기 프로덕션 운영, 장애 대응 및 안정화를 수행했습니다.",
    ),
    Project(
        "전사 AI 챗봇 | Samsung Research, 2025",
        "30,000명의 임직원이 사용하는 전사 AI 챗봇의 운영·DevOps를 1년간 담당했습니다. 개발·스테이징·프로덕션 Kubernetes 릴리스를 보안 요구사항과 연결하고 Grafana, Prometheus, OpenTelemetry 관측 환경을 구축했습니다.",
    ),
    FOLD6_PROJECT_KO,
    Project(
        "데이터 미러링 (고성능 패킷 미러링) | 삼성전자 네트워크사업부, 2021.06 - 2024.06",
        "제한된 시스템 리소스에서 초당 최대 130,000개 패킷을 미러링·전달하는 Linux 애플리케이션을 개발했습니다.",
    ),
    Project(
        "TmaxOS AI 어시스턴트 | TmaxOS, 2019 - 2020",
        "TmaxOS 기반 Siri형 AI 어시스턴트의 모델 추론, 데이터 전처리, 시스템 연동 및 비동기 애플리케이션 흐름을 개발했습니다.",
    ),
)


def variants() -> tuple[ResumeVariant, ...]:
    experiences = english_experiences()
    common_skills = (
        ("Cloud & Platform", "AWS EKS, Azure, Kubernetes, OpenShift, Docker, Helm/Helmfile, ArgoCD, GitOps"),
        ("Software", "Python, Bash, Linux, Kubernetes Operators, API and runtime integration, asynchronous flows"),
        ("Reliability & Security", "Grafana, Prometheus, OpenTelemetry, incident response, authentication, authorization, security governance"),
        ("Applied AI Systems", "Agent application delivery, existing LLM Gateway API integration, generative AI service operations, model inference"),
    )
    return (
        ResumeVariant(
            filename="Jinwon-Lee-CV-Master-2026-12.pdf",
            root_filename="CV-Eng.pdf",
            profile_link=WEBSITE_LINK,
            language="en",
            professional_title="Platform & Infra Engineer",
            summary=(
                "Platform and infrastructure engineer with about eight years of experience delivering governed agent applications, cloud platforms, and user-facing services into production.",
                "Builds and operates systems across agent runtime integration, delivery automation, access control, observability, incident response, and production stabilization.",
            ),
            evidence=(
                "Designed and operated the AX Agent Platform on AWS EKS",
                "Operations and DevOps for an enterprise AI chatbot used by 30,000 employees",
                "Operations through Korea and UK launches of a Microsoft-collaborative B2C AI service",
            ),
            skills=(
                ("Agent Platform", "AWS EKS, agent runtime integration, self-service delivery, automatic domains, existing LLM Gateway API integration"),
                ("Reliability", "Grafana, Prometheus, OpenTelemetry, incident response, rollout stabilization, high availability, auto-scaling"),
                ("Software & Delivery", "Python, Bash, Linux, Kubernetes Operators, ArgoCD, GitHub Actions, GitOps, Helm/Helmfile"),
                ("Security & Governance", "Authentication, authorization, platform security controls, policy enforcement, enterprise governance"),
            ),
            experiences=experiences,
            projects=(
                *CORE_PROJECTS_EN,
                OFFERNOW_PROJECT,
                CLUSTER_MONITORING_PROJECT,
            ),
        ),
        ResumeVariant(
            filename="Jinwon-Lee-CV-Platform-SRE-2026-12.pdf",
            root_filename="CV-Platform-SRE.pdf",
            language="en",
            professional_title="Platform & Site Reliability Engineer",
            summary=(
                "Platform and site reliability engineer with about eight years of experience building and operating cloud-native application platforms across AWS EKS, Azure, Kubernetes, and OpenShift.",
                "Combines platform software, release automation, observability, access control, and incident response to move services into reliable production operation.",
            ),
            evidence=(
                "AWS EKS agent platform with automated domains and authorized-only access",
                "Production delivery and reliability for a 30,000-employee AI service",
                "Kubernetes delivery, observability, and incident response across cloud environments",
            ),
            skills=(
                ("Platform", "AWS EKS, Kubernetes, OpenShift, Azure, Docker, Helm/Helmfile, Kubernetes Operators"),
                ("Delivery Automation", "ArgoCD, GitOps, GitHub Actions, Jenkins, CI/CD, Bash-based cluster provisioning"),
                ("Reliability", "Grafana, Prometheus, OpenTelemetry, high availability, auto-scaling, incident response"),
                ("Software & Security", "Python, Bash, Linux, API integration, authentication, authorization, security governance"),
            ),
            experiences=experiences,
            projects=(
                Project(
                    "Kubernetes Cluster Automation",
                    "Designed and developed a Bash-based one-click provisioning system for repeatable developer Kubernetes environments.",
                ),
                CLUSTER_MONITORING_PROJECT,
                OFFERNOW_PROJECT,
                Project(
                    "Data Mirroring (High-throughput Packet Mirroring), Jun. 2021 - Jun. 2024",
                    "Developed a resource-aware Linux application measured at up to 130,000 packets per second.",
                ),
                Project(
                    "Internal AX Agent Platform",
                    "Built the AX Agent Platform on AWS EKS with automatic domains, authorized-only access, enterprise security controls, and compatibility with an existing LLM Gateway API.",
                ),
            ),
        ),
        ResumeVariant(
            filename="Jinwon-Lee-CV-Applied-AI-2026-12.pdf",
            root_filename="CV-Applied-AI.pdf",
            language="en",
            professional_title="Applied AI & Platform Engineer",
            summary=(
                "Applied AI and platform engineer with about eight years of experience turning enterprise requirements into production systems, including agent application delivery, model integration, access control, rollout, and reliability engineering.",
                "Builds hands-on across Python application logic, cloud-native runtime integration, security controls, rollout, and production operations.",
            ),
            evidence=(
                "Governed AX application delivery with existing enterprise LLM Gateway integration",
                "Production delivery and reliability for an enterprise AI service used by 30,000 employees",
                "Korea and UK launches and production stabilization for an Azure-based generative AI service",
            ),
            skills=(
                ("Applied AI", "Machine translation model tuning, agent application delivery, LLM-assisted incident analysis, model inference, LLM Gateway API integration"),
                ("Software", "Python, Bash, Linux, API and runtime integration, asynchronous flows"),
                ("Cloud Platform", "AWS EKS, Azure, Kubernetes, OpenShift, Docker, Helm/Helmfile, ArgoCD"),
                ("Production Quality", "Authentication, authorization, governance, observability, incident response, rollout stabilization"),
            ),
            experiences=experiences,
            projects=(
                Project(
                    "Internal AX Agent Platform",
                    "Built the AX Agent Platform on AWS EKS with runtime adaptation, automatic domains, authorized-only access, and integration with an existing enterprise LLM Gateway API.",
                ),
                Project(
                    "Galaxy Z Fold6 Live Interpretation",
                    "Worked on tuning and performance improvement of the English-to-Korean translation model behind Galaxy Z Fold6 live interpretation.",
                ),
                Project(
                    "TmaxOS AI Assistant",
                    "Built model inference, preprocessing, system integration, and asynchronous interaction flows for an OS-level AI assistant.",
                ),
                CLUSTER_MONITORING_PROJECT,
                OFFERNOW_PROJECT,
            ),
        ),
        ResumeVariant(
            filename="Jinwon-Lee-CV-Kor-2026-12.pdf",
            root_filename="CV-Kor.pdf",
            profile_link=WEBSITE_LINK,
            language="ko",
            professional_title="플랫폼·인프라 엔지니어",
            summary=(
                "약 8년 동안 거버넌스형 Agent App, 클라우드 플랫폼 및 사용자 대상 서비스를 프로덕션까지 전달해 온 플랫폼·인프라 엔지니어입니다.",
                "Agent 런타임 연동, 배포 자동화, 접근 제어, 관측, 장애 대응 및 프로덕션 안정화를 설계부터 운영까지 직접 이어갑니다.",
            ),
            evidence=(
                "AWS EKS 기반 사내 AX Agent Platform 설계·운영",
                "30,000명 임직원 대상 사내 AI 챗봇 운영·DevOps",
                "Microsoft 협업 B2C 생성형 AI 서비스 한국·UK 출시·운영",
            ),
            skills=(
                ("Agent 플랫폼", "AWS EKS, Agent 런타임 연동, 셀프서비스 배포, 도메인 자동 발급, 기존 LLM Gateway API 연동"),
                ("신뢰성", "Grafana, Prometheus, OpenTelemetry, 장애 대응, 출시 안정화, 고가용성, 오토스케일링"),
                ("소프트웨어 & 배포", "Python, Bash, Linux, Kubernetes Operator, ArgoCD, GitHub Actions, GitOps, Helm/Helmfile"),
                ("보안 & 거버넌스", "인증, 인가, 플랫폼 보안 통제, 정책 적용, 엔터프라이즈 거버넌스"),
            ),
            experiences=korean_experiences(),
            projects=(
                *CORE_PROJECTS_KO,
                OFFERNOW_PROJECT_KO,
                Project(
                    "LLM 기반 클러스터 모니터링 | 개인 프로젝트",
                    "사내 클러스터의 오류를 감지하고 LLM으로 분석해, 문제 요약·분석 내용·해결 방법을 이메일로 전달하는 모니터링 시스템을 만들었습니다.",
                ),
            ),
        ),
    )


def build_resume(variant: ResumeVariant) -> str:
    path = os.path.join(OUTPUT_DIR, variant.filename)
    probe = path + ".layout.pdf"
    spacing: dict[int, float] = {}
    base = render_resume(variant, probe, spacing)
    for page in sorted(base.free_space):
        low, high = 0.0, MAX_SPACING
        for _ in range(18):
            mid = (low + high) / 2
            trial = render_resume(variant, probe, {**spacing, page: mid})
            fits = len(trial.free_space) == len(base.free_space) and trial.free_space[page] >= TARGET_FREE_SPACE
            low, high = (mid, high) if fits else (low, mid)
        spacing[page] = low
    os.remove(probe)
    render_resume(variant, path, spacing)
    shutil.copyfile(path, os.path.join(ROOT, variant.root_filename))
    for legacy in LEGACY_FILENAMES.get(variant.root_filename, ()):
        shutil.copyfile(path, os.path.join(OUTPUT_DIR, legacy))
    return path


def render_resume(variant: ResumeVariant, path: str, spacing: dict[int, float]) -> ResumeDocument:
    doc = ResumeDocument(path, variant.language, variant.professional_title, spacing, variant.profile_link)
    doc.header()
    doc.section("Profile" if variant.language == "en" else "프로필")
    for paragraph in variant.summary:
        doc.paragraph(paragraph)
    doc.section("Selected Evidence" if variant.language == "en" else "핵심 근거")
    doc.evidence(variant.evidence)
    doc.section("Core Skills" if variant.language == "en" else "핵심 역량")
    doc.skill_rows(variant.skills)
    doc.section("Experience" if variant.language == "en" else "경력")
    for experience in variant.experiences:
        doc.experience(experience)

    doc.new_page()

    doc.section("Selected Engineering Work" if variant.language == "en" else "주요 엔지니어링 작업")
    for project in variant.projects:
        doc.project(project)

    doc.section("Awards & Activities" if variant.language == "en" else "수상 및 활동")
    if variant.language == "en":
        doc.compact_item(
            "Finalist, SK hynix AI Hackathon 2026",
            "Nov. 2026",
            "Advanced through two online qualifying rounds to the offline finals (individual entry).",
        )
    else:
        doc.compact_item(
            "SK하이닉스 AI 해커톤 2026 본선 진출",
            "2026.11",
            "온라인 1·2차 예선(AI 기초·활용 역량, AI Native 역량 검증)을 통과해 오프라인 본선에 진출 (개인 참가)",
        )

    doc.section("Education & Research" if variant.language == "en" else "학력 & 연구")
    if variant.language == "en":
        doc.compact_item(
            "UNIST | M.S. in Computer Science and Engineering",
            "Mar. 2017 - Feb. 2019",
            "Master's thesis: Convergence Aware CNN Training | Advisors: Jiwon Seo and Sam H. Noh",
        )
        doc.compact_item(
            "UNIST | B.S. in Computer Science and Engineering, Minor in Mathematics",
            "Mar. 2012 - Feb. 2017",
            "Undergraduate research: distributed systems for AI model training with TensorFlow",
        )
    else:
        doc.compact_item(
            "UNIST | 컴퓨터공학 석사",
            "2017.03 - 2019.02",
            "석사 논문: Convergence Aware CNN Training | 지도교수: 서지원, 노삼혁",
        )
        doc.compact_item(
            "UNIST | 컴퓨터공학 학사, 수학 부전공",
            "2012.03 - 2017.02",
            "학부 연구: TensorFlow 기반 AI 모델 학습을 위한 분산 시스템",
        )

    doc.section("Publications & Language" if variant.language == "en" else "논문 & 어학")
    publications = (
        "USENIX NSDI 2019 poster: Alleviating the Network Bottleneck for CNN Distributed Training through Automatic Resource-Aware Layer Placement.",
        "arXiv 2019: Accelerated Training for CNN Distributed Deep Learning through Automatic Resource-Aware Layer Placement.",
        "ACM EuroSys 2018 poster: Improving Performance of Distributed TensorFlow using CNN Characteristics Exploiting Model Parallelism.",
        "OPIc IH (Intermediate High), Dec. 2025.",
    ) if variant.language == "en" else (
        "USENIX NSDI 2019 poster: Alleviating the Network Bottleneck for CNN Distributed Training through Automatic Resource-Aware Layer Placement.",
        "arXiv 2019: Accelerated Training for CNN Distributed Deep Learning through Automatic Resource-Aware Layer Placement.",
        "ACM EuroSys 2018 poster: Improving Performance of Distributed TensorFlow using CNN Characteristics Exploiting Model Parallelism.",
        "OPIc IH (Intermediate High), 2025.12.",
    )
    doc.bullets(publications, size=7.45, leading=10.1, gap=1.5)
    doc.save()
    return doc


# Older dated URLs stay valid but serve the latest content.
LEGACY_FILENAMES = {
    "CV-Eng.pdf": (
        "Jinwon-Lee-CV-Eng-2026-08.pdf",
        "Jinwon-Lee-CV-Eng-2026-08-v2.pdf",
        "Jinwon-Lee-CV-Eng-2026-08-v3.pdf",
        "Jinwon-Lee-CV-Master-2026-09.pdf",
        "Jinwon-Lee-CV-Master-2026-11.pdf",
    ),
    "CV-Platform-SRE.pdf": ("Jinwon-Lee-CV-Platform-SRE-2026-09.pdf", "Jinwon-Lee-CV-Platform-SRE-2026-11.pdf"),
    "CV-Applied-AI.pdf": ("Jinwon-Lee-CV-Applied-AI-2026-09.pdf", "Jinwon-Lee-CV-Applied-AI-2026-11.pdf"),
    "CV-Kor.pdf": (
        "Jinwon-Lee-CV-Kor-2026-08.pdf",
        "Jinwon-Lee-CV-Kor-2026-08-v2.pdf",
        "Jinwon-Lee-CV-Kor-2026-08-v3.pdf",
        "Jinwon-Lee-CV-Kor-2026-09.pdf",
        "Jinwon-Lee-CV-Kor-2026-11.pdf",
    ),
}


def main() -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for variant in variants():
        build_resume(variant)


if __name__ == "__main__":
    main()
