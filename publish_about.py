import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo
from jinja2 import Environment, FileSystemLoader

# Import Config (for Sections & Paths)
try:
    import config
except ImportError:
    print("Warning: Could not import config.py")
    class ConfigMock:
        SECTIONS = []
        TIMEZONE = "America/Los_Angeles"
        FOUNDING_DATE = "2025-12-07"
        RUN_SHEET_FILE = "data/run_sheet.json"
    config = ConfigMock()

# Configuration
THEME_DIR = "themes/vintage"
TEMPLATE_DIR = os.path.join(THEME_DIR, "templates")
CONTENT_FILE = "about_content.html"
OUTPUT_FILE = "output/about.html"

def publish_about():
    # 1. Load Content
    if not os.path.exists(CONTENT_FILE):
        print(f"Error: {CONTENT_FILE} not found.")
        sys.exit(1)
        
    with open(CONTENT_FILE, 'r') as f:
        content_html_raw = f.read()
        
    # Get Build Versions. FISHWRAP_VERSION is the documented contract
    # (fishwrap IMAGE_CONTRACT.md §4); capture from `fishwrap-version` and
    # pass via `-e FISHWRAP_VERSION`. No silent fallback to "Unknown".
    fishwrap_version = os.environ.get('FISHWRAP_VERSION')
    if not fishwrap_version:
        print("Error: FISHWRAP_VERSION environment variable is not set. "
              "Capture it via `fishwrap-version` (see fishwrap IMAGE_CONTRACT.md §4) "
              "and pass with -e FISHWRAP_VERSION.")
        sys.exit(1)
    dc_version = os.environ.get('DC_VERSION', 'Dev-Build')
        
    # Inject Version into Content Placeholder
    try:
        content_html = content_html_raw.format(
            fishwrap_version=fishwrap_version,
            dc_version=dc_version
        )
    except Exception as e:
        print(f"Warning: Failed to format version string: {e}")
        # Simple fallback
        content_html = content_html_raw.replace("{fishwrap_version}", fishwrap_version)
        content_html = content_html.replace("{dc_version}", dc_version)

    # 2. Load Transparency Report (Fragment)
    transparency_report = ""
    run_sheet_path = getattr(config, 'RUN_SHEET_FILE', 'data/run_sheet.json')
    fragment_path = run_sheet_path.replace('run_sheet.json', 'transparency_fragment.html')
    
    if os.path.exists(fragment_path):
        with open(fragment_path, 'r') as f:
            transparency_report = f.read()

    # 3. Prepare Context
    tz_str = getattr(config, 'TIMEZONE', "America/Los_Angeles")
    founding_date_str = getattr(config, 'FOUNDING_DATE', "2025-12-07")
    
    tz = ZoneInfo(tz_str)
    now = datetime.now(tz)
    
    founding_date = datetime.strptime(founding_date_str, "%Y-%m-%d").replace(tzinfo=tz)
    delta = now - founding_date
    issue_num = delta.days + 1
    vol_num = 1
    
    # 4. Render Template
    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR))
    template = env.get_template('layout.html')
    
    sections = getattr(config, 'SECTIONS', [])
    
    html_out = template.render(
        date_str=now.strftime("%A, %B %d, %Y"),
        time_str=now.strftime("%I:%M %p %Z"), # Added timestamp for sidebar
        vol_issue_str=f"Vol. {vol_num}, No. {issue_num}",
        sections=sections,
        content_html=content_html,
        transparency_report=transparency_report
    )

    # 6. Write Output
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    with open(OUTPUT_FILE, 'w') as f:
        f.write(html_out)
        
    print(f"Successfully published {os.path.abspath(OUTPUT_FILE)}")

if __name__ == "__main__":
    publish_about()