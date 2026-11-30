"""
AI announcement catalogue used by the after-ChatGPT event study.

Each `AICompany` entry holds:
  * the list of major product announcements (date, label) tracked for that company,
  * the "era" cut-offs used to group announcements into product generations,
  * naming used for the exported CSV / XML files.

Era rule: an announcement gets the first era whose cut-off date it is *before*;
anything on/after the last cut-off gets `final_era`.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple


@dataclass(frozen=True)
class AICompany:
    key: str                      # short id, used in file names (NVDA_<key>_summary.csv)
    display_name: str             # label used in charts
    folder: str                   # output sub-folder under data/announcements/
    xml_root: str                 # root tag of the summary XML
    company: Optional[str]        # value written to the "company" column (None = no column)
    xml_company: Optional[str]    # company="..." attribute on the XML root (None = omitted)
    color: str                    # chart colour
    geography: str                # USA / China / Europe / India
    announcements: List[Tuple[str, str]] = field(default_factory=list)
    era_cutoffs: List[Tuple[str, str]] = field(default_factory=list)  # (before-date, era)
    final_era: Optional[str] = None
    era_column: str = "era"       # column name for the era in the full-minutes CSV
    era_in_summary: bool = True   # include an "Era" column in the summary CSV
    market_notes: dict = field(default_factory=dict)  # {date: note} for special events

    def era_for(self, date: str) -> Optional[str]:
        if self.final_era is None:
            return None
        for cutoff, era in self.era_cutoffs:
            if date < cutoff:
                return era
        return self.final_era

# ────────────────────────────────────────────────────────────────────────────
# ChatGPT/OpenAI
# ────────────────────────────────────────────────────────────────────────────
OPENAI_ANNOUNCEMENTS = [
    # ── 2022 ──────────────────────────────────────────
    ("2022-11-30", "ChatGPT Launch (GPT-3.5)"),

    # ── 2023 ──────────────────────────────────────────
    ("2023-02-01", "ChatGPT Plus Launched ($20/month)"),
    ("2023-03-14", "GPT-4 Released (Multimodal)"),
    ("2023-03-23", "ChatGPT Plugins Launched"),
    ("2023-11-06", "GPT-4 Turbo + GPT Store Announced"),

    # ── 2024 ──────────────────────────────────────────
    ("2024-01-10", "GPT Store Opened to Public"),
    ("2024-05-13", "GPT-4o Released (Omni Model)"),
    ("2024-07-30", "Advanced Voice Mode Rolled Out"),
    ("2024-09-12", "OpenAI o1-preview Released"),
    ("2024-10-03", "Canvas Launched"),
    ("2024-10-31", "ChatGPT Search Launched"),
    ("2024-12-05", "o1 Full Release + ChatGPT Pro ($200/month)"),
    ("2024-12-09", "Sora Video Generation Launched"),
    ("2024-12-20", "o3 Model Announced"),

    # ── 2025 ──────────────────────────────────────────
    ("2025-01-31", "o3-mini Released (Free Tier Access)"),
    ("2025-02-27", "GPT-4.5 Released"),
    ("2025-04-16", "o3 + o4-mini Released"),
    ("2025-06-10", "o3-pro Released"),
    ("2025-08-07", "GPT-5 Released"),

    # ── 2026 (up to May) ──────────────────────────────
    ("2026-04-23", "GPT-5.5 Released"),
]

OPENAI = AICompany(
    key="openai",
    display_name="OpenAI / ChatGPT",
    folder="openai_announcements",
    xml_root="NVDAAnnouncementData",
    company=None,
    xml_company=None,
    color="#10a37f",
    geography="USA",
    announcements=OPENAI_ANNOUNCEMENTS,
    era_cutoffs=[],
    final_era=None,
    era_column="era",
    era_in_summary=False,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# Google Bard / Gemini
# ────────────────────────────────────────────────────────────────────────────
BARD_GEMINI_ANNOUNCEMENTS = [
    # ── 2023 — Bard Era ───────────────────────────────
    ("2023-02-08", "Google Bard Announced & Limited Preview"),
    ("2023-03-21", "Google Bard Public Launch (Broader Access)"),
    ("2023-05-10", "Google I/O 2023 — Bard Expansion + PaLM 2"),
    ("2023-07-13", "Bard Expanded to 40+ Languages Worldwide"),
    ("2023-09-19", "Bard Gets Google Services Integration (Maps, Flights, YouTube)"),
    ("2023-12-06", "Gemini 1.0 Announced (Ultra, Pro, Nano) — Bard Upgraded"),
    ("2023-12-13", "Gemini Pro Available to Developers via API"),

    # ── 2024 — Gemini Rebrand Era ─────────────────────
    ("2024-02-08", "Bard Renamed to Gemini + Android App Launch"),
    ("2024-02-15", "Gemini 1.5 Pro Announced (1M Token Context Window)"),
    ("2024-02-21", "Gemini Ultra 1.0 Released — Gemini Advanced Launched"),
    ("2024-05-14", "Google I/O 2024 — Gemini 1.5 Pro Upgrades + Project Astra"),
    ("2024-08-28", "Gemini Live (Real-Time Voice Mode) Launched"),
    ("2024-09-24", "Gemini 1.5 Pro-002 and Flash-002 Released"),
    ("2024-12-11", "Gemini 2.0 Flash Experimental Released"),
    ("2024-12-19", "Gemini 2.0 Flash Thinking (Reasoning Model) Released"),

    # ── 2025 — Gemini 2.x Era ─────────────────────────
    ("2025-02-05", "Gemini 2.0 Flash General Availability + 2.0 Pro Preview"),
    ("2025-03-25", "Gemini 2.5 Pro Experimental Released"),
    ("2025-05-20", "Google I/O 2025 — Gemini 2.5 + Project Mariner + Veo 2"),
    ("2025-06-10", "Gemini 2.5 Pro Deep Think + Audio Generation Released"),
    ("2025-10-01", "Gemini Enterprise Launched for Workplace AI"),
    ("2025-11-18", "Gemini 3 Pro Preview Released"),

    # ── 2026 — Gemini 3.x Era (up to May) ────────────
    ("2026-02-12", "Gemini 3 Deep Think Released"),
    ("2026-02-19", "Gemini 3.1 Pro Released"),
    ("2026-03-03", "Gemini 3.1 Flash-Lite Released"),
    ("2026-05-19", "Google I/O 2026 — Gemini 3.5 Flash + Gemini Omni Flash"),
]

BARD_GEMINI = AICompany(
    key="bard_gemini",
    display_name="Google / Gemini",
    folder="bard_gemini_announcements",
    xml_root="NVDABardGeminiData",
    company="Google",
    xml_company="Google",
    color="#4285f4",
    geography="USA",
    announcements=BARD_GEMINI_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2024-02-08", "Bard"),
    ],
    final_era="Gemini",
    era_column="product_era",
    era_in_summary=False,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# Anthropic / Claude
# ────────────────────────────────────────────────────────────────────────────
ANTHROPIC_ANNOUNCEMENTS = [
    # ── 2023 — Claude 1 & 2 Era ───────────────────────
    ("2023-03-14", "Claude 1 Public Launch (API + Claude Instant)"),
    ("2023-05-11", "Claude 100K Context Window Released"),
    ("2023-07-11", "Claude 2 Released — Public Access + 100K Tokens"),
    ("2023-11-21", "Claude 2.1 Released — 200K Context Window"),

    # ── 2024 — Claude 3 Era ───────────────────────────
    ("2024-03-04", "Claude 3 Family Launched (Haiku, Sonnet, Opus)"),
    ("2024-05-30", "Tool Use GA Across Claude 3 on API + Bedrock + Vertex"),
    ("2024-06-20", "Claude 3.5 Sonnet Released — Beats Opus at Lower Cost"),
    ("2024-07-09", "Claude.ai Artifacts Launched (Interactive Canvas)"),
    ("2024-08-22", "Prompt Caching Launched on Claude API"),
    ("2024-10-22", "Claude 3.5 Sonnet v2 + Computer Use Public Beta"),
    ("2024-10-22", "Claude 3.5 Haiku Announced + Claude for Desktop Beta"),
    ("2024-11-13", "Model Context Protocol (MCP) Introduced"),
    ("2024-12-12", "Claude 3.5 Haiku Generally Available"),

    # ── 2025 — Claude 3.7 + Claude 4 Era ─────────────
    ("2025-02-24", "Claude 3.7 Sonnet Launched — Hybrid Reasoning Model"),
    ("2025-02-24", "Claude Code Research Preview Launched"),
    ("2025-03-12", "Web Search Launched in Claude"),
    ("2025-04-09", "Claude for Education Released"),
    ("2025-05-22", "Claude Opus 4 + Claude Sonnet 4 Launched"),
    ("2025-05-22", "Claude Code Generally Available"),
    ("2025-08-01", "Claude Opus 4.1 Released"),
    ("2025-09-01", "Claude Sonnet 4.5 Released"),
    ("2025-10-15", "Claude Haiku 4.5 Released"),
    ("2025-10-20", "Claude Code Web Version + Sandboxing Launched"),
    ("2025-11-01", "Claude Opus 4.5 Released"),

    # ── 2026 — Claude 4.6+ Era (up to May) ───────────
    ("2026-01-30", "Claude Cowork Research Preview Launched"),
    ("2026-02-05", "Claude Opus 4.6 Released — 1M Token Context Window"),
    ("2026-02-17", "Claude Sonnet 4.6 Released"),
    ("2026-04-01", "Claude Opus 4.7 Released"),
    ("2026-05-28", "Claude Opus 4.8 Released"),
]

ANTHROPIC = AICompany(
    key="anthropic",
    display_name="Anthropic / Claude",
    folder="anthropic_announcements",
    xml_root="NVDAAnthropicData",
    company="Anthropic",
    xml_company="Anthropic",
    color="#cc785c",
    geography="USA",
    announcements=ANTHROPIC_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2024-03-04", "Claude 1-2"),
        ("2025-02-24", "Claude 3"),
        ("2026-01-01", "Claude 3.7-4"),
    ],
    final_era="Claude 4.6+",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# Grok / xAI
# ────────────────────────────────────────────────────────────────────────────
GROK_ANNOUNCEMENTS = [
    # ── 2023 — Grok 1 Era ─────────────────────────────
    ("2023-11-03", "Grok 1 Launched (Beta for X Premium+)"),

    # ── 2024 — Grok 1.5 & Grok 2 Era ─────────────────
    ("2024-03-17", "Grok 1 Open-Sourced (Apache 2.0 License)"),
    ("2024-03-29", "Grok 1.5 Announced — 128K Context Window"),
    ("2024-04-12", "Grok 1.5 Vision (Multimodal) Announced"),
    ("2024-05-15", "Grok 1.5 Released to All X Premium Users"),
    ("2024-08-14", "Grok 2 + Grok 2 Mini Released — Image Generation Added"),
    ("2024-09-19", "xAI API Public Beta Launched ($25 Free Credits)"),
    ("2024-12-11", "Grok Free for All X Users + Web & iOS App Beta"),

    # ── 2025 — Grok 3 & Grok 4 Era ───────────────────
    ("2025-01-09", "Standalone Grok iOS App Officially Launched"),
    ("2025-02-04", "Standalone Grok Android App Launched"),
    ("2025-02-18", "Grok 3 Released — Think Mode + DeepSearch"),
    ("2025-02-20", "Grok 3 Made Free for All Users — Tops App Store"),
    ("2025-03-22", "Grok Standalone App Global Expansion"),
    ("2025-04-18", "xAI Acquires X (Twitter) for $45B"),
    ("2025-05-28", "xAI + Telegram Integration Announced ($300M Deal)"),
    ("2025-07-09", "Grok 4 + Grok 4 Heavy Released — Multi-Agent Architecture"),
    ("2025-11-17", "Grok 4.1 Default Model Rollout Begins"),
    ("2025-11-19", "Grok 4.1 + Grok 4.1 Fast Officially Released + Agent Tools API"),

    # ── 2026 — Grok 4.2+ Era (up to May) ─────────────
    ("2026-01-28", "Grok Imagine API Launched — Video Generation"),
    ("2026-02-17", "Grok 4.2 Released as Public Beta"),
    ("2026-03-03", "Grok 4.20 Beta 2 Released"),
    ("2026-04-17", "Grok 4.3 Beta Released"),
]

GROK = AICompany(
    key="grok",
    display_name="xAI / Grok",
    folder="grok_announcements",
    xml_root="NVDAGrokData",
    company="xAI",
    xml_company="xAI",
    color="#ffffff",
    geography="USA",
    announcements=GROK_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2024-08-14", "Grok 1 / 1.5"),
        ("2025-02-18", "Grok 2"),
        ("2025-07-09", "Grok 3"),
        ("2026-01-01", "Grok 4"),
    ],
    final_era="Grok 4.2+",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# Mistral AI
# ────────────────────────────────────────────────────────────────────────────
MISTRAL_ANNOUNCEMENTS = [
    # ── 2023 — Foundation Era ─────────────────────────
    ("2023-09-27", "Mistral 7B Released Open-Source (Apache 2.0)"),
    ("2023-12-11", "Mistral Medium Released + $415M Series A Funding"),
    ("2023-12-27", "Mixtral 8x7B Released — Mixture of Experts Open-Source"),

    # ── 2024 — Mistral Large & Le Chat Era ───────────
    ("2024-02-26", "Mistral Large Released + Le Chat Chatbot Launched"),
    ("2024-04-17", "Mixtral 8x22B Released — 141B Parameter MoE"),
    ("2024-05-29", "Codestral Released — First Code Generation Model (22B)"),
    ("2024-06-11", "Mistral AI Raises $645M Series B at $6B Valuation"),
    ("2024-07-18", "Mistral Large 2 + Mistral NeMo Released (NVIDIA Collab)"),
    ("2024-07-16", "Mathstral Released — Mathematical Reasoning Model"),
    ("2024-09-11", "Pixtral 12B Released — First Multimodal Model"),
    ("2024-10-16", "Ministral 3B + Ministral 8B Released"),
    ("2024-11-18", "Pixtral Large (124B) + Mistral Large 2.1 Released"),

    # ── 2025 — Mistral 3 & Magistral Era ─────────────
    ("2025-01-15", "Mistral Small 3 Released — Open-Source 24B Model"),
    ("2025-01-13", "Codestral 25.01 Released — 256K Context Window"),
    ("2025-02-17", "Mistral Saba Released — Middle East & South Asia Focus"),
    ("2025-03-22", "Mistral Small 3.1 Released — Multimodal Upgrade"),
    ("2025-05-21", "Devstral Released — Open-Source SWE Agent Model"),
    ("2025-06-04", "Magistral Released — Mistral's First Reasoning Model"),
    ("2025-09-01", "Magistral Medium 1.2 + Magistral Small 1.2 Released"),
    ("2025-09-15", "Mistral AI Raises €1.7B Series C at €11.7B Valuation"),
    ("2025-12-02", "Mistral Large 3 Released — 675B MoE Open-Weight Frontier"),
    ("2025-12-10", "Devstral 2 + Devstral Small 2 Released"),

    # ── 2026 — Mistral Vibe Era (up to May) ──────────
    ("2026-03-16", "Mistral Small 4 Released — Unified Reasoning + Vision"),
    ("2026-03-23", "Voxtral TTS Released — First Open-Weight Audio Model"),
    ("2026-05-01", "Le Chat Rebranded to Mistral Vibe + Agent Platform"),
]

MISTRAL = AICompany(
    key="mistral",
    display_name="Mistral AI",
    folder="mistral_announcements",
    xml_root="NVDAMistralData",
    company="Mistral AI",
    xml_company="Mistral AI",
    color="#ff6b35",
    geography="Europe",
    announcements=MISTRAL_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2024-02-26", "Early / Open-Source"),
        ("2025-01-01", "Mistral Large / Le Chat"),
        ("2025-12-02", "Magistral / Reasoning"),
    ],
    final_era="Mistral Large 3 / Vibe",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# GitHub Copilot
# ────────────────────────────────────────────────────────────────────────────
COPILOT_ANNOUNCEMENTS = [
    # ── 2021 — Technical Preview Era ──────────────────
    ("2021-06-29", "GitHub Copilot Technical Preview Announced (VS Code)"),
    ("2021-10-27", "GitHub Copilot Neovim Plugin Released"),
    ("2021-10-29", "GitHub Copilot JetBrains Plugin Released"),

    # ── 2022 — General Availability ───────────────────
    ("2022-06-22", "GitHub Copilot GA — Paid Launch ($10/month)"),

    # ── 2023 — Copilot X & Chat Era ───────────────────
    ("2023-02-14", "Copilot for Business Launched ($19/user/month)"),
    ("2023-03-22", "GitHub Copilot X Announced — GPT-4 + Chat + Voice"),
    ("2023-07-20", "Copilot Chat Public Beta for Business Users"),
    ("2023-11-08", "GitHub Universe — Copilot Chat GA + Enterprise Preview"),
    ("2023-12-01", "Copilot Chat Generally Available for All Users"),

    # ── 2024 — Enterprise & Workspace Era ─────────────
    ("2024-02-27", "GitHub Copilot Enterprise GA ($39/user/month)"),
    ("2024-04-30", "GitHub Copilot Workspace Technical Preview Announced"),
    ("2024-10-29", "Multi-Model Support Launched (Claude, GPT-4o, Gemini)"),
    ("2024-12-19", "GitHub Copilot Free Tier Launched — 2,000 Completions/month"),

    # ── 2025 — Agentic Era ────────────────────────────
    ("2025-02-06", "Copilot Visual Code Generation from Images"),
    ("2025-04-04", "Agent Mode GA in VS Code — Autonomous Multi-File Editing"),
    ("2025-05-19", "Copilot Chat Open-Sourced Under MIT License"),
    ("2025-05-28", "GitHub Copilot Coding Agent Announced at MS Build"),
    ("2025-07-10", "Agent Mode Expanded to JetBrains, Eclipse, Xcode"),
    ("2025-09-15", "Copilot Cloud Agent Announced — Background PR Creation"),
    ("2025-10-22", "GitHub Universe 2025 — AGENTS.md + MCP Integration"),
    ("2025-11-12", "Copilot Extensions Deprecated — MCP Replaces Them"),

    # ── 2026 — Cloud Agent & Max Plan Era (up to May) ─
    ("2026-01-15", "Cloud Agent General Availability"),
    ("2026-03-15", "Agent Mode Full Parity in JetBrains — Custom Sub-Agents"),
    ("2026-04-24", "Copilot Max Plan Launched — Usage-Based Billing"),
    ("2026-05-29", "Copilot Free Tier Restructured — Student Plan Introduced"),
]

COPILOT = AICompany(
    key="copilot",
    display_name="GitHub Copilot",
    folder="copilot_announcements",
    xml_root="NVDACopilotData",
    company="GitHub / Microsoft",
    xml_company="GitHub/Microsoft",
    color="#6e40c9",
    geography="USA",
    announcements=COPILOT_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2023-11-08", "Copilot GA / X"),
        ("2024-10-29", "Enterprise / Workspace"),
        ("2025-09-15", "Agent Mode"),
    ],
    final_era="Cloud Agent / Agentic",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# Perplexity AI
# ────────────────────────────────────────────────────────────────────────────
PERPLEXITY_ANNOUNCEMENTS = [
    # ── 2022 — Launch Era ─────────────────────────────
    ("2022-12-07", "Perplexity AI Answer Engine Publicly Launched"),

    # ── 2023 — Early Growth Era ───────────────────────
    ("2023-01-01", "Perplexity iOS App Launched"),
    ("2023-03-28", "Series A $25.6M Raised + Mobile App Announced"),
    ("2023-08-23", "Series B $73.6M Raised — 10M Monthly Users Milestone"),

    # ── 2024 — Pro & Enterprise Era ───────────────────
    ("2024-01-04", "Perplexity Pro Subscription Launched ($20/month)"),
    ("2024-04-23", "Series B Extension — $62.7M at $1B Valuation"),
    ("2024-05-14", "Perplexity Pages Launched — AI-Generated Web Pages"),
    ("2024-06-17", "SoftBank Strategic Partnership + $1B Valuation Confirmed"),
    ("2024-07-25", "Series C $250M Raised at $3B Valuation"),
    ("2024-10-15", "Perplexity Finance Tools + Reasoning Mode in Pro Search"),
    ("2024-11-19", "Perplexity AI Shopping Assistant Launched"),
    ("2024-12-16", "Perplexity Spaces Launched — Collaborative Research"),
    ("2024-12-19", "Carbon Acquisition — Enhanced Enterprise Data Connectivity"),

    # ── 2025 — Sonar API & Comet Era ──────────────────
    ("2025-01-22", "Sonar API Launched — Real-Time Search for Developers"),
    ("2025-01-23", "Perplexity Assistant Launched — Rival to Google Assistant"),
    ("2025-01-28", "DeepSeek R1 Integrated into Perplexity"),
    ("2025-01-30", "Sonar Reasoning API Launched"),
    ("2025-03-11", "Series D $500M Raised at $9B Valuation"),
    ("2025-05-19", "Perplexity Labs Launched — Spreadsheet & Report Generation"),
    ("2025-07-02", "Perplexity Max Launched ($200/month) + Comet Preview"),
    ("2025-07-09", "Comet Browser Released for Windows & macOS"),
    ("2025-09-01", "Perplexity Search API for Developers GA"),
    ("2025-09-15", "Series E Funding — $20B Valuation"),
    ("2025-10-01", "Comet Browser Free for All Users"),
    ("2025-11-20", "Comet Browser Android Released"),
    ("2025-12-01", "Perplexity Computer (AI Agent) Announced"),

    # ── 2026 — Computer & Agentic Era (up to May) ─────
    ("2026-01-15", "Publisher Program Launched — $42.5M Payout Pool"),
    ("2026-02-10", "Advertising Abandoned — Subscription-Only Model"),
    ("2026-03-18", "Comet Browser iOS Released + Made Free Globally"),
    ("2026-04-01", "Computer in Microsoft 365 Apps Launched"),
    ("2026-05-15", "Personal Computer for Mac Launched"),
]

PERPLEXITY = AICompany(
    key="perplexity",
    display_name="Perplexity AI",
    folder="perplexity_announcements",
    xml_root="NVDAPerplexityData",
    company="Perplexity AI",
    xml_company="Perplexity AI",
    color="#20b2aa",
    geography="USA",
    announcements=PERPLEXITY_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2024-01-04", "Launch / Early Growth"),
        ("2025-01-22", "Pro / Enterprise"),
        ("2025-07-09", "Sonar API / Agentic"),
    ],
    final_era="Comet / Computer",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# DeepSeek
# ────────────────────────────────────────────────────────────────────────────
DEEPSEEK_ANNOUNCEMENTS = [
    # ── 2023 — Foundation Era ─────────────────────────
    ("2023-11-02", "DeepSeek Coder Released — First Open-Source Code Model"),
    ("2023-11-29", "DeepSeek-LLM (7B & 67B) Released — General Purpose Models"),

    # ── 2024 — V2 & Coder Era ─────────────────────────
    ("2024-01-11", "DeepSeek-MoE Released — Mixture of Experts Architecture"),
    ("2024-03-14", "DeepSeek-VL Released — Vision-Language Model"),
    ("2024-05-07", "DeepSeek-V2 Released — Strong MoE Performance, Low Cost"),
    ("2024-06-17", "DeepSeek-Coder-V2 Released — 236B, Beats GPT-4 on Coding"),
    ("2024-07-16", "DeepSeek-V2.5 Update Released"),
    ("2024-09-05", "DeepSeek-V2.5-0905 Update + API Pricing Cut"),
    ("2024-12-26", "DeepSeek-V3 Released — 671B MoE, MIT License, $6M Training"),

    # ── 2025 — R1 Global Disruption Era ───────────────
    ("2025-01-10", "DeepSeek Chatbot App Launched (iOS + Android)"),
    ("2025-01-20", "DeepSeek-R1 Released — Reasoning Model Rivals OpenAI o1"),
    ("2025-01-27", "DeepSeek #1 on US App Store — NVDA Stock Drops 18%"),
    ("2025-03-24", "DeepSeek-V3-0324 Released — Improved Reasoning + Coding"),
    ("2025-04-30", "DeepSeek-Prover-V2 Released — Mathematical Proof Model"),
    ("2025-05-28", "DeepSeek-R1-0528 Released — Major R1 Upgrade, MIT License"),
    ("2025-08-01", "DeepSeek-V3.1 Released — DeepThink Toggle Mode"),

    # ── 2026 — V4 Era (up to May) ─────────────────────
    ("2026-04-24", "DeepSeek-V4 Pro + V4 Flash Released — Open-Source"),
]

DEEPSEEK = AICompany(
    key="deepseek",
    display_name="DeepSeek",
    folder="deepseek_announcements",
    xml_root="NVDADeepSeekData",
    company="DeepSeek",
    xml_company="DeepSeek",
    color="#c084fc",
    geography="China",
    announcements=DEEPSEEK_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2024-12-26", "V1 / V2 / Coder"),
        ("2025-03-24", "V3 / R1 Disruption"),
        ("2026-01-01", "R1 Upgrades / V3.x"),
    ],
    final_era="V4",
    era_column="era",
    era_in_summary=True,
    market_notes={"2025-01-27": "🚨 HISTORIC — NVDA -17% this day"},
)

# ────────────────────────────────────────────────────────────────────────────
# Qwen / Alibaba AI
# ────────────────────────────────────────────────────────────────────────────
QWEN_ANNOUNCEMENTS = [
    # ── 2023 — Qwen 1 Era ─────────────────────────────
    ("2023-04-11", "Tongyi Qianwen (Qwen) Announced at Alibaba Cloud Summit"),
    ("2023-08-03", "Qwen-7B Open-Source Weights Released (Apache 2.0)"),
    ("2023-09-25", "Qwen Approved by Chinese Government for Public Release"),
    ("2023-11-02", "Qwen-1.8B Released — Low-Latency Edge Deployment"),
    ("2023-12-14", "Qwen-72B + Qwen-1.8B Weights Released for Download"),

    # ── 2024 — Qwen 1.5 & Qwen 2 Era ─────────────────
    ("2024-02-04", "Qwen1.5 Released — 6 Model Sizes (0.5B to 72B)"),
    ("2024-04-02", "Qwen1.5-32B Released"),
    ("2024-04-25", "Qwen1.5-110B Released — Largest Open-Source MoE at Time"),
    ("2024-05-11", "Qwen-Max-0428 Unveiled — Flagship API Model"),
    ("2024-06-06", "Qwen2 Released — 5 Sizes, Beats Llama 3 70B"),
    ("2024-07-16", "Qwen2-Audio Released — Voice Chat Mode"),
    ("2024-08-09", "Qwen2-Audio-Instruct Released — Improved Audio-Language"),
    ("2024-09-05", "Qwen2-VL Released — Vision-Language Multimodal Model"),
    ("2024-09-19", "Qwen2.5 Series Released — 7 Sizes, 100+ Languages"),
    ("2024-11-12", "Qwen2.5-Coder-32B Released — Matches GPT-4o on Coding"),
    ("2024-11-28", "QwQ-32B-Preview Released — First Qwen Reasoning Model"),

    # ── 2025 — Qwen 2.5-Max, QwQ & Qwen3 Era ─────────
    ("2025-01-28", "Qwen2.5-Max Released — Outperforms DeepSeek V3"),
    ("2025-02-25", "Qwen2.5-Max Open-Source Weights Released"),
    ("2025-03-05", "QwQ-32B GA Released — Full Reasoning Model"),
    ("2025-03-24", "Qwen2.5-VL-32B Released — Visual Reasoning Upgrade"),
    ("2025-03-27", "Qwen2.5-Omni Released — Multimodal Text + Audio + Video"),
    ("2025-04-29", "Qwen3 Released — 235B MoE, Hybrid Thinking Mode"),
    ("2025-07-21", "Qwen3-235B-A22B-Instruct-2507 Released — 256K Context"),
    ("2025-08-15", "Qwen-Image-Edit Released — Semantic Image Editing"),

    # ── 2026 — Qwen 3.x Era (up to May) ──────────────
    ("2026-01-26", "Qwen3-Max-Thinking Released — Flagship Reasoning Model"),
    ("2026-02-04", "Qwen3.5 Released — Agentic Coding + MCP Support"),
    ("2026-03-02", "Alibaba Unifies Brand — All AI Products Renamed Qwen"),
    ("2026-04-02", "Qwen3.6-Plus Released — Agentic Coding Benchmark Leader"),
    ("2026-04-15", "Qwen3.6-35B-A3B Released — Open-Weight MoE"),
    ("2026-04-22", "Qwen3.6-27B Released"),
    ("2026-05-18", "Qwen3.7 Max + Plus Released — Latest Flagship Models"),
]

QWEN = AICompany(
    key="qwen",
    display_name="Alibaba / Qwen",
    folder="qwen_announcements",
    xml_root="NVDAQwenData",
    company="Alibaba / Qwen",
    xml_company="Alibaba/Qwen",
    color="#ff4500",
    geography="China",
    announcements=QWEN_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2024-06-06", "Qwen 1 / 1.5"),
        ("2024-11-28", "Qwen 2 / 2.5"),
        ("2025-04-29", "QwQ / Qwen2.5-Max"),
        ("2026-01-01", "Qwen 3"),
    ],
    final_era="Qwen 3.x / 3.7",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# Kimi / Moonshot AI
# ────────────────────────────────────────────────────────────────────────────
KIMI_ANNOUNCEMENTS = [
    # ── 2023 — Kimi Launch Era ────────────────────────
    ("2023-10-09", "Kimi Chat Launched — World's First 200K Chinese Char Context"),
    ("2023-11-16", "Kimi Chat Public Release — 128K Token Context Window"),

    # ── 2024 — Long Context & Growth Era ─────────────
    ("2024-02-19", "Moonshot AI Raises $1B — Valuation $2.5B (Alibaba-Led)"),
    ("2024-03-18", "Kimi 2 Million Character Context Window Beta Launched"),
    ("2024-07-01", "Kimi Context Caching Feature Public Beta on Open Platform"),
    ("2024-10-11", "Kimi Explore Edition Launched — Autonomous AI Search"),
    ("2024-11-15", "Moonshot AI Raises $300M — Valuation Hits $3.3B (Tencent)"),
    ("2024-11-20", "Kimi AI Video Generation Internal Beta Begins"),

    # ── 2025 — K-Series Revolution Era ───────────────
    ("2025-01-20", "Kimi K1.5 Released — Matches OpenAI o1 on Math + Coding"),
    ("2025-02-18", "Kimi Latest Model Announced — Continuous Upgrade Pipeline"),
    ("2025-04-15", "Kimi-VL Released — First Open-Source Multimodal Model (16B MoE)"),
    ("2025-06-10", "Kimi-Dev-72B Released — Open-Source Coding Model"),
    ("2025-06-25", "Kimi-VL-Thinking Released — Reasoning Vision Model"),
    ("2025-07-11", "Kimi K2 Released + Open-Sourced — 1T Parameter MoE"),
    ("2025-09-05", "Kimi K2-Instruct-0905 Updated — 256K Context, 69.2% SWEbench"),
    ("2025-09-26", "Kimi OK Computer (Agent Mode) Alpha Launched"),
    ("2025-10-15", "Kimi Linear Released — 48B MoE with Delta Attention"),
    ("2025-11-06", "Kimi K2 Thinking Released — Chain-of-Thought Reasoning"),
    ("2025-12-31", "Moonshot AI Completes $500M Series C — 10B+ Yuan Cash Reserve"),

    # ── 2026 — K2.x Multimodal Era (up to May) ───────
    ("2026-01-27", "Kimi K2.5 Released — 1T MoE, Native Multimodal + Agent Swarm"),
    ("2026-02-17", "Moonshot AI Raises $700M — Valuation Exceeds $10B"),
    ("2026-04-20", "Kimi K2.6 Released — Enhanced Coding + Multi-Agent"),
]

KIMI = AICompany(
    key="kimi",
    display_name="Moonshot / Kimi",
    folder="kimi_announcements",
    xml_root="NVDAKimiData",
    company="Moonshot AI / Kimi",
    xml_company="Moonshot AI / Kimi",
    color="#ffd700",
    geography="China",
    announcements=KIMI_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2025-01-20", "Kimi 1 / Long Context"),
        ("2025-07-11", "K1.5 / Kimi-VL"),
        ("2026-01-27", "K2 / K2 Thinking"),
    ],
    final_era="K2.5 / K2.6",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# Meta AI / Llama
# ────────────────────────────────────────────────────────────────────────────
META_ANNOUNCEMENTS = [
    # ── 2023 — Llama 1 & 2 Era ────────────────────────
    ("2023-02-24", "Llama 1 Released — First Meta Open-Source LLM"),
    ("2023-07-18", "Llama 2 Released — Open Commercial License, 70B Model"),
    ("2023-07-18", "Llama 2 x Microsoft Azure Partnership Announced"),
    ("2023-09-27", "Meta AI Assistant Launched on WhatsApp/Instagram/FB/Messenger"),
    ("2023-11-06", "Meta Connect — AI Features + Ray-Ban Meta Glasses Launched"),

    # ── 2024 — Llama 3 Era ────────────────────────────
    ("2024-01-18", "Meta FAIR + GenAI Teams Merged Into Unified AI Division"),
    ("2024-04-18", "Llama 3 Released — 8B & 70B, Open Standard for Its Time"),
    ("2024-04-18", "Meta AI Assistant Upgraded with Llama 3 + Image Generation"),
    ("2024-07-23", "Llama 3.1 Released — 405B Competes with GPT-4 Open-Weight"),
    ("2024-09-25", "Llama 3.2 Released — First Multimodal + Edge Models"),
    ("2024-09-25", "Meta Connect 2024 — Ray-Ban Meta Glasses AI + Orion AR Preview"),
    ("2024-12-06", "Llama 3.3 Released — 70B Matches 3.1-405B at Lower Cost"),

    # ── 2025 — Llama 4 & Meta AI App Era ─────────────
    ("2025-03-11", "Llama 1 Billion Downloads Milestone Announced"),
    ("2025-04-05", "Llama 4 Scout + Maverick Released — First MoE + Multimodal"),
    ("2025-04-29", "LlamaCon 2025 — Llama API Launched + Meta AI Standalone App"),
    ("2025-05-14", "Meta AI Reaches 1 Billion Monthly Active Users"),
    ("2025-05-20", "Llama for Startups Program Launched"),
    ("2025-06-19", "V-JEPA 2 Released — Advanced Visual Learning Research Model"),
    ("2025-06-30", "Meta Superintelligence Labs (MSL) Founded"),
    ("2025-09-17", "Meta Connect 2025 — Ray-Ban Meta Display + Oakley AI Glasses"),

    # ── 2026 — Muse Spark Era (up to May) ────────────
    ("2026-04-08", "Muse Spark Released — First Model from Meta Superintelligence Labs"),
    ("2026-04-29", "LlamaCon 2026 Held — AI Infrastructure + Model Roadmap"),
]

META = AICompany(
    key="meta",
    display_name="Meta / Llama",
    folder="meta_announcements",
    xml_root="NVDAMetaData",
    company="Meta AI / Llama",
    xml_company="Meta AI / Llama",
    color="#0668e1",
    geography="USA",
    announcements=META_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2024-04-18", "Llama 1 / 2"),
        ("2025-04-05", "Llama 3 / 3.x"),
        ("2026-01-01", "Llama 4 / Meta AI App"),
    ],
    final_era="Muse Spark / MSL",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# ByteDance / Doubao AI
# ────────────────────────────────────────────────────────────────────────────
BYTEDANCE_ANNOUNCEMENTS = [
    # ── 2023 — Doubao Launch Era ──────────────────────
    ("2023-08-17", "Doubao (AI Chatbot) Invitation-Only Beta Launched"),
    ("2023-09-12", "Doubao Public Release — China's First Major AI Chatbot"),

    # ── 2024 — Doubao Large Model & Price War Era ─────
    ("2024-05-15", "Doubao Large Model Officially Released — 99% Price Cut"),
    ("2024-05-15", "Doubao API Enterprise Platform (Volcano Engine) Launched"),
    ("2024-08-21", "Doubao Major Upgrade — 20.3% Overall Capability Increase"),
    ("2024-09-24", "Doubao Video Generation Model Preview Released"),
    ("2024-10-16", "Volcano Engine FORCE Conference — Doubao Vision + Updates"),
    ("2024-12-18", "Doubao 1.8 + Seedance 1.5 Pro Released — 50T Daily Tokens"),

    # ── 2025 — Seed Series & Reasoning Era ───────────
    ("2025-01-22", "Doubao 1.5 Pro + 1.5-Vision-Pro Released"),
    ("2025-04-17", "Seed-Thinking-v1.5 Public Beta — Beats DeepSeek R1"),
    ("2025-05-13", "Seed1.5-VL Released — SOTA on 38/60 Multimodal Benchmarks"),
    ("2025-06-15", "Seedance Video Generation Model First Released"),
    ("2025-08-01", "Doubao Surpasses DeepSeek — #1 China AI App by MAU"),
    ("2025-11-11", "Doubao-Seed-Code Released — Advanced Coding Reasoning Model"),
    ("2025-12-05", "Doubao-Seed-ASR-2.0 Released — Speech Recognition Model"),
    ("2025-12-18", "Volcano Engine FORCE Winter — Doubao 1.8 + Seedance 1.5 Pro"),
    ("2025-12-24", "Doubao DAU Surpasses 100 Million — China's #1 AI App"),

    # ── 2026 — Seed 2.0 Era (up to May) ──────────────
    ("2026-02-12", "Seedance 2.0 Integrated into Doubao App — Went Viral"),
    ("2026-02-14", "Doubao Seed 2.0 Officially Launched — 155M Weekly Users"),
]

BYTEDANCE = AICompany(
    key="bytedance",
    display_name="ByteDance / Doubao",
    folder="bytedance_announcements",
    xml_root="NVDAByteDanceData",
    company="ByteDance / Doubao",
    xml_company="ByteDance / Doubao",
    color="#fe2c55",
    geography="China",
    announcements=BYTEDANCE_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2024-05-15", "Doubao Beta / Launch"),
        ("2025-01-22", "Doubao Large Model / Price War"),
        ("2025-12-01", "Seed Series / Reasoning"),
    ],
    final_era="Seed 2.0 / 100M DAU",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# Microsoft Copilot
# ────────────────────────────────────────────────────────────────────────────
MSCOPILOT_ANNOUNCEMENTS = [
    # ── 2023 — Bing Chat / Copilot Launch Era ─────────
    ("2023-02-07", "Bing Chat Launched — GPT-4 Powered AI Search (1M Waitlist)"),
    ("2023-03-16", "Bing Chat Opens to Public — No Waitlist Required"),
    ("2023-03-17", "Microsoft 365 Copilot First Announced at Work Trend Index"),
    ("2023-05-23", "Microsoft Build 2023 — Copilot Integrated into Windows 11"),
    ("2023-07-18", "Microsoft Inspire — M365 Copilot Priced at $30/user/month"),
    ("2023-09-21", "Microsoft Copilot Unified Brand Announced + Windows Rollout"),
    ("2023-09-26", "Copilot Rolls Out in Windows 11 + Bing + Edge"),
    ("2023-11-01", "Microsoft 365 Copilot GA for Enterprise — Word/Excel/Teams"),
    ("2023-11-15", "Bing Chat Rebranded to Microsoft Copilot — Unified Naming"),
    ("2023-12-26", "Copilot Standalone App Launched on Android"),

    # ── 2024 — Copilot+ PC & Pro Era ──────────────────
    ("2024-01-15", "Copilot Pro Launched ($20/month) — Seat Minimum Removed"),
    ("2024-01-25", "Dedicated Copilot Key Announced for Windows Keyboards"),
    ("2024-05-20", "Copilot+ PC Announced — On-Device AI, Recall Feature"),
    ("2024-05-21", "Microsoft Build 2024 — Copilot Studio GA + Team Copilot"),
    ("2024-06-18", "Copilot+ PCs Go on Sale — First AI PC Category"),
    ("2024-09-16", "M365 Copilot Phase 2 — OneDrive Integration + AI Agents"),
    ("2024-10-01", "Copilot Wave 2 — Copilot Pages + Agents in M365"),
    ("2024-11-19", "Microsoft Ignite 2024 — Copilot Actions + Researcher Agent"),

    # ── 2025 — Agentic Copilot Era ────────────────────
    ("2025-01-15", "Microsoft 365 Copilot App Launched — Unified Work Assistant"),
    ("2025-04-04", "Copilot Reaches 100M Monthly Active Users (Commercial)"),
    ("2025-05-19", "Microsoft Build 2025 — Copilot Studio + MCP + AI Agents"),
    ("2025-09-17", "Microsoft Ignite 2025 — Copilot Vision + Deep Research"),
    ("2025-11-24", "GPT-5 Rolls Out to Copilot Studio — GA for US/EU"),

    # ── 2026 — Copilot 100M MAU Era (up to May) ───────
    ("2026-01-15", "Copilot on WhatsApp Discontinued"),
    ("2026-03-01", "Copilot Surpasses 100M Monthly Active Users Confirmed"),
    ("2026-03-24", "Copilot Chat Available in Teams Chats, Channels & Meetings"),
    ("2026-04-04", "Microsoft 50th Anniversary — Copilot Vision Demos"),
    ("2026-05-19", "Microsoft Build 2026 — Copilot Agentic Loops + Multi-Agent"),
]

MSCOPILOT = AICompany(
    key="mscopilot",
    display_name="Microsoft Copilot",
    folder="mscopilot_announcements",
    xml_root="NVDAMSCopilotData",
    company="Microsoft Copilot",
    xml_company="Microsoft Copilot",
    color="#00a4ef",
    geography="USA",
    announcements=MSCOPILOT_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2023-11-01", "Bing Chat / Launch"),
        ("2024-05-20", "M365 Copilot / Enterprise"),
        ("2025-01-15", "Copilot+ PC / Pro"),
        ("2026-01-01", "Agentic Copilot"),
    ],
    final_era="100M MAU / Build 2026",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# NVIDIA AI
# ────────────────────────────────────────────────────────────────────────────
NVIDIA_ANNOUNCEMENTS = [
    # ── 2023 — GTC & First AI Models Era ─────────────
    ("2023-03-21", "GTC 2023 Keynote — H100 DGX + NeMo LLM Framework + AI Era"),
    ("2023-05-28", "DGX GH200 Supercomputer Announced — Grace Hopper Superchip"),
    ("2023-08-08", "Nemotron-3 8B Released — NVIDIA's First Chat LLM"),
    ("2023-11-13", "NVIDIA AI Foundation Models Launched — NeMo Guardrails GA"),

    # ── 2024 — Blackwell + NIM + Nemotron Models Era ─
    ("2024-03-18", "GTC 2024 Keynote — Blackwell B200 GPU + Project GR00T"),
    ("2024-03-18", "NVIDIA NIM Microservices Announced at GTC 2024"),
    ("2024-04-09", "Blackwell B200 Architecture Deep-Dive Released"),
    ("2024-06-02", "NVIDIA AI Enterprise 5.0 Launched — NIM GA"),
    ("2024-06-17", "Nemotron-4 340B Released — Open Synthetic Data Model"),
    ("2024-07-30", "Minitron / Nemotron-Mini-4B Released — Pruned Model"),
    ("2024-10-29", "Llama-3.1-Nemotron-70B Released — Best Open Instruct Model"),
    ("2024-11-18", "Nemotron-2 Nano 8B Released — Reasoning Model"),

    # ── 2025 — Cosmos + GR00T + Reasoning Models Era ─
    ("2025-01-06", "CES 2025 — Cosmos World Foundation Model + Project DIGITS"),
    ("2025-01-07", "NVIDIA Cosmos Released — Physical AI Video World Models"),
    ("2025-03-18", "GTC 2025 Keynote — Rubin GPU + DGX Spark + GR00T N1"),
    ("2025-03-18", "Isaac GR00T N1 Released — Humanoid Robot Foundation Model"),
    ("2025-03-18", "Llama Nemotron Family Announced — Reasoning Agent Models"),
    ("2025-05-19", "Llama-Nemotron Reasoning Models GA — Super + Ultra Released"),
    ("2025-06-10", "Nemotron-H 47B Released — Hybrid Mamba-Transformer"),
    ("2025-09-01", "Nemotron Nano 2 9B Released — Hybrid Reasoning Model"),
    ("2025-12-15", "Nemotron 3 Family Announced — Nano/Super/Ultra (MoE)"),

    # ── 2026 — Nemotron 3 GA + GR00T N1.7 (up to May)─
    ("2026-03-14", "Nemotron 3 Nano + Super GA — Open Agentic AI Models"),
    ("2026-03-17", "GTC 2026 — GR00T N1.7 + Nemotron 3 Ultra + Rubin Platform"),
    ("2026-04-01", "Nemotron 3 Ultra GA — 550B MoE Frontier Model"),
    ("2026-05-19", "NVIDIA at Computex 2026 — Next-Gen AI Platform Roadmap"),
]

NVIDIA_AI = AICompany(
    key="nvidia_ai",
    display_name="NVIDIA AI",
    folder="nvidia_announcements",
    xml_root="NVDANvidiaAIData",
    company="NVIDIA",
    xml_company="NVIDIA",
    color="#76b900",
    geography="USA",
    announcements=NVIDIA_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2024-03-18", "NeMo / First Models"),
        ("2025-01-06", "Blackwell / NIM / Nemotron"),
        ("2025-12-15", "Cosmos / GR00T / Reasoning"),
    ],
    final_era="Nemotron 3 / Agentic",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# Sarvam AI
# ────────────────────────────────────────────────────────────────────────────
SARVAM_ANNOUNCEMENTS = [
    # ── 2023 — Founding & Funding Era ─────────────────
    ("2023-12-07", "Sarvam AI $41M Series A — Lightspeed + Khosla + Peak XV"),

    # ── 2024 — Platform Launch Era ────────────────────
    ("2024-08-13", "Sarvam Full-Stack GenAI Platform Launched — 10 Indian Languages"),
    ("2024-08-13", "Shuka 1.0 Released — India's First Open-Source AudioLM"),
    ("2024-08-13", "Bulbul v1 TTS Released — Indian Language Text-to-Speech"),
    ("2024-08-13", "Saaras ASR Released — Indian Language Speech Recognition"),
    ("2024-10-24", "Sarvam-1 Released — 2B Indic LLM Trained From Scratch"),

    # ── 2025 — IndiaAI Mission & Sovereign LLM Era ────
    ("2025-04-26", "India Govt Selects Sarvam Under IndiaAI Mission — Sovereign LLM"),
    ("2025-05-01", "Bulbul v2 Released — 11 Indian Language TTS Upgrade"),
    ("2025-05-23", "Sarvam-M Released — 24B Hybrid Reasoning Model"),
    ("2025-06-07", "Sarvam-Translate Released — 22 Indian Language Translation"),

    # ── 2026 — 14 Launches & Flagship LLMs (up to May)─
    ("2026-02-05", "Bulbul V3 Released — 35+ Voices, 11 Languages (Day 1 of 14)"),
    ("2026-02-05", "Sarvam Vision Released — 3B VLM for OCR & Document Parsing"),
    ("2026-02-10", "Saaras V3 Released — 22 Indian Languages + English ASR"),
    ("2026-02-14", "Sarvam Edge Announced — On-Device AI for Offline India"),
    ("2026-02-18", "Sarvam-30B + Sarvam-105B Released at India AI Impact Summit"),
    ("2026-02-20", "Sarvam-105B Beta (Indus) Released to Public"),
    ("2026-03-01", "Sarvam Startup Program Launched — API Credits for Indian Startups"),
]

SARVAM = AICompany(
    key="sarvam",
    display_name="Sarvam AI",
    folder="sarvam_announcements",
    xml_root="NVDASarvamData",
    company="Sarvam AI",
    xml_company="Sarvam AI",
    color="#ff9933",
    geography="India",
    announcements=SARVAM_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2025-04-26", "Platform / First Models"),
        ("2026-02-05", "IndiaAI Mission / Sovereign LLM"),
    ],
    final_era="30B / 105B Flagship LLMs",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# Baidu AI / ERNIE Bot
# ────────────────────────────────────────────────────────────────────────────
BAIDU_ANNOUNCEMENTS = [
    # ── 2023 — ERNIE Bot Launch Era ───────────────────
    ("2023-03-16", "ERNIE Bot Launched — China's First ChatGPT Rival (Invited)"),
    ("2023-06-07", "ERNIE 3.5 Released — Multimodal + Plugin Support"),
    ("2023-08-31", "ERNIE Bot Public Launch — Chinese Regulatory Approval"),
    ("2023-10-17", "ERNIE 4.0 Launched at Baidu World 2023 — Major Upgrade"),
    ("2023-12-28", "ERNIE Bot Surpasses 100M Users Announced"),

    # ── 2024 — ERNIE 4.0 Turbo & Scale Era ───────────
    ("2024-04-16", "ERNIE Bot Daily API Calls Exceed 200M — 85K Enterprise Clients"),
    ("2024-06-28", "ERNIE 4.0 Turbo Released — 300M Users Milestone"),
    ("2024-08-28", "Baidu Create 2024 — ERNIE 4.0 Turbo + Apollo Go Updates"),
    ("2024-11-12", "ERNIE Bot Reaches 430M Users"),
    ("2024-11-14", "Baidu World 2024 — Kunlunxin M100 AI Chip + New ERNIE"),

    # ── 2025 — ERNIE 4.5 / X1 & Open-Source Era ──────
    ("2025-02-12", "Baidu Announces ERNIE 5.0 + ERNIE Bot Deep Search Launch"),
    ("2025-03-16", "ERNIE 4.5 + ERNIE X1 (Reasoning) Released — Free to All"),
    ("2025-04-01", "ERNIE Bot Becomes Completely Free for All Users"),
    ("2025-04-25", "Baidu Create 2025 — ERNIE 4.5 Turbo + X1 Turbo Released"),
    ("2025-06-30", "ERNIE 4.5 Series Open-Sourced on Hugging Face"),
    ("2025-09-09", "ERNIE X1.1 Released — Upgraded Reasoning Model"),

    # ── 2026 — ERNIE 5.0 / Agent Era (up to May) ─────
    ("2026-01-10", "ERNIE-5.0-0110 Enters Global Top 10 on LMArena Leaderboard"),
    ("2026-03-01", "DuMate General-Purpose Agent Launched by Baidu"),
    ("2026-04-29", "ERNIE 5.1 Released — Latest Stable ERNIE Model"),
]

BAIDU = AICompany(
    key="baidu",
    display_name="Baidu / ERNIE",
    folder="baidu_announcements",
    xml_root="NVDABaiduData",
    company="Baidu / ERNIE",
    xml_company="Baidu AI / ERNIE",
    color="#2932e1",
    geography="China",
    announcements=BAIDU_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2024-06-28", "ERNIE Bot / 4.0"),
        ("2025-03-16", "ERNIE 4.0 Turbo / Scale"),
        ("2026-01-01", "ERNIE 4.5 / X1 / Open-Source"),
    ],
    final_era="ERNIE 5.0 / Agent",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

# ────────────────────────────────────────────────────────────────────────────
# Tencent AI / Hunyuan
# ────────────────────────────────────────────────────────────────────────────
TENCENT_ANNOUNCEMENTS = [
    # ── 2023 — Hunyuan Launch Era ─────────────────────
    ("2023-09-07", "Hunyuan LLM Officially Released at Global Digital Ecosystem Summit"),
    ("2023-12-22", "Hunyuan First to Pass National Large Model Compliance Test"),

    # ── 2024 — Yuanbao + Multimodal Era ──────────────
    ("2024-05-14", "Hunyuan Text-to-Image (DiT) Open-Sourced for Free Commercial Use"),
    ("2024-05-30", "Tencent Yuanbao AI Chatbot Launched on App Stores"),
    ("2024-09-16", "Tencent Global Digital Summit 2024 — AI Agents + MoE Upgrade"),
    ("2024-11-05", "Hunyuan-Large (MoE 389B) + Hunyuan3D-1.0 Open-Sourced"),
    ("2024-12-03", "HunyuanVideo Released — Largest Open-Source Video Gen Model (13B)"),

    # ── 2025 — Reasoning + Agentic Era ───────────────
    ("2025-02-13", "Yuanbao Adds DeepSeek-R1 + Hunyuan T1-Preview Reasoning"),
    ("2025-03-01", "Hunyuan TurboS Released — Hybrid Transformer-Mamba MoE"),
    ("2025-03-06", "HunyuanVideo-I2V Released — Image-to-Video Model"),
    ("2025-04-01", "Hunyuan Turbo Updated — Enhanced Reasoning Capabilities"),
    ("2025-05-09", "HunyuanCustom Released — Customized Video Generation"),
    ("2025-07-10", "WAIC 2025 — HunyuanWorld-1.0 + Tairos Robotics Platform"),
    ("2025-07-15", "Hunyuan TurboS Flagship Version Launched — Full Reasoning"),
    ("2025-09-16", "Tencent Global Digital Summit 2025 — Agentic AI + Hunyuan Updates"),
    ("2025-12-08", "Hunyuan 2.0 Released — 406B MoE, 256K Context, Think + Instruct"),

    # ── 2026 — Hy3 & WeChat AI Era (up to May) ───────
    ("2026-04-16", "Hunyuan 3D World Model 2.0 Released"),
    ("2026-04-23", "Hunyuan Hy3 Preview Released + Open-Sourced — 295B MoE"),
]

TENCENT = AICompany(
    key="tencent",
    display_name="Tencent / Hunyuan",
    folder="tencent_announcements",
    xml_root="NVDATencentData",
    company="Tencent / Hunyuan",
    xml_company="Tencent / Hunyuan",
    color="#07c160",
    geography="China",
    announcements=TENCENT_ANNOUNCEMENTS,
    era_cutoffs=[
        ("2024-11-05", "Hunyuan Launch / Yuanbao"),
        ("2025-07-10", "Reasoning / Agentic Models"),
        ("2026-01-01", "Hunyuan 2.0 / Summit"),
    ],
    final_era="Hy3 / WeChat AI",
    era_column="era",
    era_in_summary=True,
    market_notes={},
)

ALL_COMPANIES = [
    OPENAI,
    BARD_GEMINI,
    ANTHROPIC,
    GROK,
    MISTRAL,
    COPILOT,
    PERPLEXITY,
    DEEPSEEK,
    QWEN,
    KIMI,
    META,
    BYTEDANCE,
    MSCOPILOT,
    NVIDIA_AI,
    SARVAM,
    BAIDU,
    TENCENT,
]
