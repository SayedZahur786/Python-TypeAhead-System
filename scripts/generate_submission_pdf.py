#!/usr/bin/env python3
"""Generate consolidated submission PDF from project documentation."""

from datetime import datetime, timezone
from pathlib import Path

from fpdf import FPDF

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "SUBMISSION_REPORT.pdf"
IMAGE = ROOT / "image.png"


class SubmissionPDF(FPDF):
    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(120, 120, 120)
            self.cell(0, 8, "Search Typeahead System - Submission Report", align="R")
            self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

    def title_page(self):
        self.add_page()
        self.set_font("Helvetica", "B", 24)
        self.set_text_color(22, 33, 62)
        self.ln(40)
        self.cell(0, 12, "Search Typeahead System", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 14)
        self.set_text_color(80, 80, 80)
        self.cell(0, 10, "Consolidated Submission Report", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(8)
        self.set_font("Helvetica", "", 11)
        self.cell(0, 8, f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}", align="C", new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 8, "Repository: github.com/SayedZahur786/Python-TypeAhead-System", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(20)
        self.set_font("Helvetica", "", 11)
        self.set_text_color(40, 40, 40)
        contents = [
            "1. Architecture Diagram and Explanation",
            "2. Dataset Source and Loading Instructions",
            "3. API Documentation",
            "4. Design Choices and Trade-offs",
            "5. Performance Report",
        ]
        self.cell(0, 8, "Contents", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)
        for item in contents:
            self.cell(0, 7, f"  {item}", new_x="LMARGIN", new_y="NEXT")

    def section_title(self, num: str, title: str):
        self.add_page()
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(22, 33, 62)
        self.cell(0, 10, f"{num}. {title}", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)
        self.set_draw_color(67, 97, 238)
        self.set_line_width(0.8)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(6)

    def subheading(self, text: str):
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(40, 40, 40)
        self.cell(0, 8, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def body(self, text: str):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def bullet(self, text: str):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5.5, f"- {text}")
        self.ln(1)

    def code_block(self, text: str):
        self.set_font("Courier", "", 9)
        self.set_fill_color(245, 247, 250)
        self.set_text_color(20, 20, 20)
        for line in text.strip().split("\n"):
            self.cell(0, 5, "  " + line, fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

    def table(self, headers: list[str], rows: list[list[str]], col_widths: list[int] | None = None):
        if col_widths is None:
            width = 190 / len(headers)
            col_widths = [width] * len(headers)
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(67, 97, 238)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 7, h, border=1, fill=True)
        self.ln()
        self.set_font("Helvetica", "", 9)
        self.set_text_color(30, 30, 30)
        fill = False
        for row in rows:
            if fill:
                self.set_fill_color(238, 242, 255)
            else:
                self.set_fill_color(255, 255, 255)
            for i, cell in enumerate(row):
                self.cell(col_widths[i], 6, str(cell)[:40], border=1, fill=True)
            self.ln()
            fill = not fill
        self.ln(3)


def build_pdf() -> Path:
    pdf = SubmissionPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.title_page()

    # --- Section 1: Architecture ---
    pdf.section_title("1", "Architecture Diagram and Explanation")
    pdf.subheading("System Overview")
    pdf.body(
        "The Search Typeahead System provides real-time search suggestions as users type. "
        "It combines a React frontend, FastAPI backend, distributed in-memory cache, and SQLite persistence."
    )
    pdf.subheading("Architecture Diagram")
    pdf.code_block(
        """
        +-----------+     +-----------+     +------------------+     +----------+
        |  Frontend | --> |  FastAPI  | --> | Distributed Cache| --> |  SQLite  |
        | React/Vite|     |  Backend  |     | (3 nodes + ring) |     | Database |
        +-----------+     +-----------+     +------------------+     +----------+
        """
    )
    pdf.subheading("Component Responsibilities")
    components = [
        "Frontend: Search input (300ms debounce), suggestion dropdown, keyboard navigation, loading/error states.",
        "FastAPI Backend: REST APIs (/suggest, /search, /trending, /metrics, /cache/debug), orchestrates all services.",
        "Distributed Cache: 3 logical nodes (node-1, node-2, node-3), consistent hashing with 150 virtual nodes, TTL 300s.",
        "SQLite Database: queries table (query, count, recent_count, updated_at) and metrics table.",
        "Batch Write Aggregator: In-memory buffer, flush every 10 seconds OR 100 updates.",
        "Trending Engine: recent_count tracking, decay factor 0.8 every 60s, score = count*0.7 + recent_count*0.3.",
        "Metrics Collector: cache hits/misses, DB reads/writes, request count, p50/p95 latency.",
    ]
    for c in components:
        pdf.bullet(c)

    pdf.subheading("Suggest Request Flow")
    pdf.code_block(
        'User types "iph"\n'
        "  -> Frontend debounces 300ms\n"
        "  -> GET /suggest?q=iph\n"
        "  -> Hash prefix -> ConsistentHashRing -> CacheNode\n"
        "  -> Cache HIT: return cached suggestions\n"
        "  -> Cache MISS: SQLite prefix query -> cache result -> return"
    )

    pdf.subheading("Search Request Flow")
    pdf.code_block(
        'User submits "iphone"\n'
        '  -> POST /search {"query": "iphone"}\n'
        "  -> Batch buffer += 1 for query and recent_count\n"
        "  -> Cache invalidated for all prefixes of query\n"
        "  -> Background flush writes aggregated counts to SQLite"
    )

    # --- Section 2: Dataset ---
    pdf.section_title("2", "Dataset Source and Loading Instructions")
    pdf.subheading("Dataset Source")
    pdf.body(
        "Dataset was programmatically generated using template-based query generation and "
        "Zipf-distributed popularity counts. No manual download is required."
    )
    pdf.bullet("Source script: scripts/generate_dataset.py")
    pdf.bullet("Output file: data/search_queries.csv")
    pdf.bullet("Columns: query, count")
    pdf.bullet("Total unique queries: 100,001")
    pdf.bullet("Categories: Phones, Laptops, Programming, Tutorials, Shopping, Travel, Food, Movies, Books, Jobs, AI, Technology")
    pdf.bullet("Popularity distribution: Zipf-style (count = 1,000,000 / rank^0.8 + random jitter)")

    pdf.subheading("Dataset Validation Results")
    pdf.table(
        ["Check", "Result", "Detail"],
        [
            ["Row count >= 100,000", "PASS", "100,001 rows"],
            ["No empty queries", "PASS", ""],
            ["No duplicate rows", "PASS", ""],
            ["All counts > 0", "PASS", "min=101, max=1,000,041"],
        ],
        [70, 30, 90],
    )

    pdf.subheading("Loading Instructions")
    pdf.body("Step 1 - Generate dataset:")
    pdf.code_block("python scripts/generate_dataset.py")
    pdf.body("Step 2 - Load CSV into SQLite:")
    pdf.code_block("python scripts/load_database.py")
    pdf.body("Step 3 - One-command setup (recommended):")
    pdf.code_block(".\\start.ps1 setup    # Windows\nmake setup          # Linux/Mac")
    pdf.body("Database file created at: data/typeahead.db")

    # --- Section 3: API ---
    pdf.section_title("3", "API Documentation")
    apis = [
        (
            "GET /suggest?q=<prefix>",
            "Fetch typeahead suggestions for a prefix.",
            'curl "http://localhost:8000/suggest?q=iphone"\n'
            'Response: [{"query": "iphone 15", "score": 1000}, ...]\n'
            "Behavior: Case-insensitive, prefix match, max 10 results, sorted by count descending.",
        ),
        (
            "POST /search",
            "Submit a search query and update counts.",
            'curl -X POST http://localhost:8000/search \\\n'
            '  -H "Content-Type: application/json" \\\n'
            '  -d \'{"query": "iphone"}\'\n'
            'Response: {"message": "Searched"}',
        ),
        (
            "GET /trending",
            "Top 10 trending queries using recency-aware scoring.",
            "curl http://localhost:8000/trending\n"
            "Score formula: count * 0.7 + recent_count * 0.3",
        ),
        (
            "GET /cache/debug?prefix=<prefix>",
            "Debug cache routing and hit/miss status.",
            'curl "http://localhost:8000/cache/debug?prefix=iphone"\n'
            'Response: {"cacheNode": "node-2", "hit": true}',
        ),
        (
            "GET /metrics",
            "System performance metrics.",
            "curl http://localhost:8000/metrics\n"
            "Returns: cache_hits, cache_misses, db_reads, db_writes, p50/p95 latency",
        ),
    ]
    for name, purpose, example in apis:
        pdf.subheading(name)
        pdf.body(purpose)
        pdf.code_block(example)

    # --- Section 4: Design choices ---
    pdf.section_title("4", "Design Choices and Trade-offs")
    pdf.subheading("Key Design Decisions")
    decisions = [
        "FastAPI + SQLite: Zero-config, simple deployment, sufficient for assignment scale.",
        "In-memory distributed cache: Meets consistent hashing requirements without Redis/Kafka.",
        "Batch write aggregation: 99% write reduction with acceptable durability trade-off.",
        "Zipf dataset generation: Realistic popularity skew without external downloads.",
        "Weighted trending formula: Balances historical popularity (70%) with recency (30%).",
        "Consistent hashing: 150 virtual nodes per physical node for even key distribution.",
    ]
    for d in decisions:
        pdf.bullet(d)

    pdf.subheading("Architecture Trade-offs")
    pdf.table(
        ["Decision", "Benefit", "Cost"],
        [
            ["Batch writes", "99% fewer DB writes", "Data loss window on crash"],
            ["In-memory cache", "Sub-ms cache hits", "Lost on restart"],
            ["SQLite", "Simple deployment", "Single-writer limit"],
            ["Trending decay", "Fresh rankings", "Historical queries fade"],
        ],
        [45, 70, 75],
    )

    pdf.subheading("Batch Write Trade-offs")
    pdf.bullet("Flush triggers: every 10 seconds OR every 100 updates (whichever comes first).")
    pdf.bullet("Crash before flush: buffered updates since last flush are lost.")
    pdf.bullet("Data loss window: up to 10 seconds under light load, or time to accumulate 100 updates under heavy load.")
    pdf.bullet("Write reduction: 1,000 searches -> ~10 DB writes (99% reduction).")

    pdf.subheading("Trending Search Design")
    pdf.bullet("Each search increments recent_count by 1.")
    pdf.bullet("Decay worker applies recent_count *= 0.8 every 60 seconds.")
    pdf.bullet("Prevents permanently over-ranking short-lived spikes.")
    pdf.bullet("Cache invalidated on search via prefix-based invalidation.")
    pdf.body("GET /suggest sorts by all-time count (basic ranking). GET /trending uses recency-aware scoring (enhanced ranking).")

    pdf.subheading("Consistent Hashing Results")
    pdf.table(
        ["Node", "Keys (of 10,000)", "Percentage"],
        [["node-1", "3,355", "33.6%"], ["node-2", "3,422", "34.2%"], ["node-3", "3,223", "32.2%"]],
        [50, 70, 70],
    )
    pdf.body("When adding node-4: 24.8% of keys move, 75.2% remain unchanged.")

    # --- Section 5: Performance ---
    pdf.section_title("5", "Performance Report")
    pdf.body("Measured via scripts/performance_test.py (200 suggest requests + 10 search submissions).")

    pdf.subheading("Latency Metrics")
    pdf.table(
        ["Metric", "Value"],
        [["Average latency", "1.6 ms"], ["P50 latency", "1.15 ms"], ["P95 latency", "4.34 ms"], ["Total requests", "200"]],
        [95, 95],
    )

    pdf.subheading("Cache Performance")
    pdf.table(
        ["Metric", "Value"],
        [
            ["Cache hits", "177"],
            ["Cache misses", "23"],
            ["Cache hit rate", "88.5%"],
            ["DB reads", "23"],
            ["DB writes", "10 (batched)"],
        ],
        [95, 95],
    )

    pdf.subheading("Batch Write Reduction")
    pdf.table(
        ["Scenario", "Searches", "DB Writes"],
        [["Without batching", "1,000", "1,000"], ["With batching", "1,000", "10"]],
        [70, 60, 60],
    )
    pdf.body("Write reduction: 99.0%")

    pdf.subheading("Validation Summary")
    pdf.table(
        ["Test Suite", "Result"],
        [["Backend tests (pytest)", "35/35 passed"], ["Frontend tests (vitest)", "6/6 passed"], ["Validation script", "28/28 passed"]],
        [120, 70],
    )

    if IMAGE.exists():
        pdf.add_page()
        pdf.subheading("Screenshot: Typeahead UI")
        pdf.image(str(IMAGE), x=15, w=180)
        pdf.ln(5)
        pdf.body('Typing "iph" shows 10 prefix-matching suggestions sorted by popularity score.')

    pdf.output(str(OUTPUT))
    return OUTPUT


if __name__ == "__main__":
    path = build_pdf()
    print(f"Generated: {path}")
