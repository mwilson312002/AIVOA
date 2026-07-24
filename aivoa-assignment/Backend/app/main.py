from contextlib import asynccontextmanager
import html

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import selectinload

from app.api.routes import router
from app.core.config import settings
from app.db.session import SessionLocal
from app.db.session import Base, engine
from app.models.complaint import Complaint


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title='AIVOA Complaint Management API', version='1.0.0', lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'] if settings.cors_origins == '*' else [origin.strip() for origin in settings.cors_origins.split(',')],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(router)


def _render_admin_dashboard() -> str:
    db = SessionLocal()
    try:
        complaints = db.query(Complaint).options(selectinload(Complaint.ai_result)).order_by(Complaint.id.desc()).all()
        total_complaints = len(complaints)
        open_complaints = sum(1 for complaint in complaints if complaint.status != 'Closed')
        critical_complaints = sum(1 for complaint in complaints if complaint.ai_result and complaint.ai_result.severity == 'Critical')

        def _field(label: str, value: str, input_type: str = 'text') -> str:
            name = label.lower().replace(' ', '_')
            return f'<label><span>{label}</span><input type="{input_type}" name="{name}" value="{html.escape(value or "")}" /></label>'

        def _textarea(label: str, value: str, rows: int = 3) -> str:
            name = label.lower().replace(' ', '_')
            return f'<label class="wide"><span>{label}</span><textarea name="{name}" rows="{rows}">{html.escape(value or "")}</textarea></label>'

        def _form(action: str, complaint: Complaint | None = None) -> str:
            ai_result = complaint.ai_result if complaint else None
            return f'''
            <form class="record-form" method="post" action="{action}">
                <div class="form-grid">
                    {_field('Customer Name', complaint.customer_name if complaint else '')}
                    {_field('Product Name', complaint.product_name if complaint else '')}
                    {_field('Product Strength', complaint.strength if complaint else '')}
                    {_field('Batch Number', complaint.batch_number if complaint else '')}
                    {_field('Manufacturing Date', complaint.manufacturing_date if complaint else '', 'date')}
                    {_field('Expiry Date', complaint.expiry_date if complaint else '', 'date')}
                    {_field('Affected Quantity', complaint.quantity if complaint else '')}
                    {_field('Status', complaint.status if complaint else 'Draft')}
                    {_textarea('Complaint Description', complaint.description if complaint else '', 4)}
                    {_textarea('Summary', ai_result.summary if ai_result else '', 3)}
                    {_field('Severity', ai_result.severity if ai_result else 'Minor')}
                    {_field('Risk Level', ai_result.risk_level if ai_result else 'Low')}
                    {_field('Next Action', ai_result.next_action if ai_result else '')}
                    {_textarea('Recommendation', ai_result.recommendation if ai_result else '', 3)}
                    {_textarea('Root Cause', ai_result.root_cause if ai_result else '', 3)}
                </div>
                <div class="form-actions">
                    <button class="button primary" type="submit">Save</button>
                </div>
            </form>
            '''

        cards = []
        for complaint in complaints:
            ai_result = complaint.ai_result
            cards.append(
                f'''
                <article class="record-card panel">
                    <div class="record-head">
                        <div>
                            <p class="eyebrow">Complaint #{html.escape(str(complaint.id))}</p>
                            <h2>{html.escape(complaint.customer_name or 'Unnamed complaint')}</h2>
                            <p class="muted">{html.escape(complaint.product_name or 'Unknown product')} · Batch {html.escape(complaint.batch_number or 'N/A')}</p>
                        </div>
                        <span class="pill">{html.escape(ai_result.severity if ai_result else complaint.status)}</span>
                    </div>
                    {_form(f'/admin/complaints/{complaint.id}/update', complaint)}
                    <form method="post" action="/admin/complaints/{complaint.id}/delete" onsubmit="return confirm('Delete this complaint?');">
                        <button class="button secondary danger" type="submit">Delete</button>
                    </form>
                </article>
                '''
            )

        complaint_rows = ''.join(cards) if cards else '<div class="empty-state">No complaints stored yet.</div>'

        return f"""
<!doctype html>
<html lang="en">
    <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <title>AIVOA Admin Dashboard</title>
        <style>
            :root {{
                color-scheme: dark;
                --bg: #08111d;
                --panel: rgba(10, 18, 31, 0.9);
                --panel-border: rgba(154, 179, 207, 0.14);
                --text: #e8f0f8;
                --muted: #9eb2c7;
                --accent: #40d8b7;
                --accent-2: #6fa8ff;
                --warn: #f8c66b;
            }}
            * {{ box-sizing: border-box; }}
            body {{
                margin: 0;
                min-height: 100vh;
                font-family: Inter, Segoe UI, system-ui, sans-serif;
                color: var(--text);
                background:
                    radial-gradient(circle at top left, rgba(111, 168, 255, 0.18), transparent 28%),
                    radial-gradient(circle at right top, rgba(64, 216, 183, 0.12), transparent 24%),
                    linear-gradient(180deg, #06101b 0%, #091522 100%);
            }}
            .shell {{ width: min(1180px, calc(100% - 2rem)); margin: 0 auto; padding: 2rem 0 3rem; }}
            .hero {{ display: grid; gap: 1rem; grid-template-columns: 1.5fr 0.8fr; align-items: end; margin-bottom: 1.25rem; }}
            .eyebrow {{ text-transform: uppercase; letter-spacing: .22em; font-size: .76rem; color: var(--accent-2); margin: 0 0 .5rem; font-weight: 700; }}
            h1 {{ margin: 0; font-size: clamp(2.2rem, 4vw, 4.5rem); line-height: .98; letter-spacing: -0.05em; max-width: 12ch; }}
            .lede {{ color: var(--muted); max-width: 62ch; margin-top: .85rem; line-height: 1.6; }}
            .panel {{ background: var(--panel); border: 1px solid var(--panel-border); border-radius: 24px; box-shadow: 0 24px 70px rgba(0,0,0,.28); backdrop-filter: blur(18px); }}
            .summary {{ padding: 1.2rem; }}
            .summary-grid {{ display: grid; gap: .85rem; grid-template-columns: repeat(2, minmax(0, 1fr)); }}
            .metric {{ padding: 1rem; border-radius: 18px; background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.08); }}
            .metric span {{ display: block; color: var(--muted); font-size: .85rem; margin-bottom: .35rem; }}
            .metric strong {{ font-size: 1.5rem; }}
            .actions {{ display: flex; gap: .75rem; flex-wrap: wrap; margin-top: 1rem; }}
            a.button, .button {{ display: inline-flex; align-items: center; justify-content: center; padding: .85rem 1.1rem; border-radius: 999px; border: 0; text-decoration: none; font-weight: 700; cursor: pointer; }}
            .button.primary, a.button.primary {{ background: linear-gradient(135deg, var(--accent-2), var(--accent)); color: #05111a; }}
            .button.secondary, a.button.secondary {{ background: rgba(255,255,255,.08); color: var(--text); border: 1px solid rgba(255,255,255,.1); }}
            .grid {{ display: grid; gap: 1rem; grid-template-columns: repeat(12, minmax(0, 1fr)); margin-top: 1rem; }}
            .card {{ padding: 1.15rem; }}
            .span-4 {{ grid-column: span 4; }}
            .span-8 {{ grid-column: span 8; }}
            .span-12 {{ grid-column: span 12; }}
            .card h2 {{ margin: 0 0 .75rem; font-size: 1.1rem; }}
            .muted {{ color: var(--muted); }}
            table {{ width: 100%; border-collapse: collapse; }}
            th, td {{ padding: .8rem .75rem; text-align: left; border-bottom: 1px solid rgba(255,255,255,.08); }}
            th {{ color: var(--muted); font-size: .82rem; text-transform: uppercase; letter-spacing: .08em; }}
            .pill {{ display: inline-flex; padding: .35rem .6rem; border-radius: 999px; background: rgba(64,216,183,.12); color: #9bf4df; font-size: .8rem; }}
            .section {{ margin-top: 1rem; }}
            .section-head {{ display: flex; justify-content: space-between; gap: 1rem; align-items: center; margin-bottom: 1rem; }}
            .record-grid {{ display: grid; gap: 1rem; }}
            .record-card {{ padding: 1rem; }}
            .record-head {{ display: flex; justify-content: space-between; gap: 1rem; align-items: start; margin-bottom: .9rem; }}
            .record-form {{ display: grid; gap: .75rem; }}
            .form-grid {{ display: grid; gap: .75rem; grid-template-columns: repeat(2, minmax(0, 1fr)); }}
            .form-grid label {{ display: grid; gap: .35rem; }}
            .form-grid label span {{ color: var(--muted); font-size: .83rem; }}
            .form-grid input, .form-grid textarea {{ width: 100%; border-radius: 14px; border: 1px solid rgba(255,255,255,.1); background: rgba(255,255,255,.05); color: var(--text); padding: .8rem .9rem; font: inherit; }}
            .form-grid textarea {{ resize: vertical; }}
            .form-grid .wide {{ grid-column: 1 / -1; }}
            .form-actions {{ display: flex; justify-content: flex-end; gap: .75rem; margin-top: .25rem; }}
            .button.danger {{ background: rgba(248, 198, 107, .12); color: #ffd99b; border: 1px solid rgba(248, 198, 107, .22); }}
            .empty-state {{ padding: 1rem; color: var(--muted); }}
            @media (max-width: 960px) {{
                .hero, .grid {{ grid-template-columns: 1fr; }}
                .span-4, .span-8, .span-12 {{ grid-column: span 1; }}
                .form-grid {{ grid-template-columns: 1fr; }}
            }}
        </style>
    </head>
    <body>
        <main class="shell">
            <section class="hero">
                <div>
                    <p class="eyebrow">AIVOA Operations Center</p>
                    <h1>Complaint intelligence dashboard</h1>
                    <p class="lede">A focused backend admin surface for complaint intake, AI assessment, and operational review. Use this page to add, edit, and remove complaints without cluttering the main workspace.</p>
                    <div class="actions">
                        <a class="button primary" href="/docs">Open API Docs</a>
                        <a class="button secondary" href="/health">Health Check</a>
                    </div>
                </div>
                <aside class="panel summary">
                    <p class="eyebrow">Live status</p>
                    <div class="summary-grid">
                        <div class="metric"><span>Total complaints</span><strong>{total_complaints}</strong></div>
                        <div class="metric"><span>Open complaints</span><strong>{open_complaints}</strong></div>
                        <div class="metric"><span>Critical AI flags</span><strong>{critical_complaints}</strong></div>
                        <div class="metric"><span>Persistence</span><strong>SQLite</strong></div>
                    </div>
                </aside>
            </section>

            <section class="section panel card">
                <div class="section-head">
                    <div>
                        <p class="eyebrow">Create new complaint</p>
                        <h2>Add complaint record</h2>
                    </div>
                    <span class="pill">Editable admin</span>
                </div>
                {_form('/admin/complaints')}
            </section>

            <section class="section">
                <div class="section-head">
                    <div>
                        <p class="eyebrow">Backend</p>
                        <h2>Complaint records</h2>
                    </div>
                    <p class="muted">{total_complaints} total · {open_complaints} open · {critical_complaints} critical</p>
                </div>
                <div class="record-grid">{complaint_rows}</div>
            </section>
        </main>
    </body>
</html>
                """
    finally:
        db.close()


@app.get('/admin', response_class=HTMLResponse)
def admin_dashboard() -> HTMLResponse:
        return HTMLResponse(_render_admin_dashboard())


@app.get('/')
def root() -> dict[str, str]:
    return {
        'status': 'ok',
        'message': 'AIVOA Complaint Management API is running.',
        'docs': '/docs',
    }


@app.get('/health')
def health() -> dict[str, str]:
    return {'status': 'ok'}


