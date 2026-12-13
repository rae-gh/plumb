# 2026-12-13	ralcraft	run_reports: settings dict in, figures, PDF and HTML out
# 2026-12-13	ralcraft	run_file: a settings file, its folder searched for uploads
from pathlib import Path
from plumb import __version__
from plumb.report import settings as rs
from plumb.report.data import make_sections
from plumb.report.figures import section_figures
from plumb.report.pdf import make_pdf
from plumb.report.html import make_html


def run_reports(settings, folder=None, formats=("pdf", "html"), names=None, directory=None, stamp=None, files=None):
    # every report in the settings (or those named); files are written to folder as <name>.pdf and <name>.html;
    # uploaded files (upload:name) are read from their set's folder, or else from files
    rs.check(settings)
    stamp = stamp or f"plumb-bio {__version__}"
    results = {}
    for report in settings["reports"]:
        if names is not None and report["name"] not in names:
            continue
        structures, sections = make_sections(settings, report, directory, files=files)
        result = {"structures": structures, "sections": sections}
        if "figures" in formats or "html" in formats:
            result["figures"] = section_figures(sections)
        stem = Path(folder) / file_name(report["name"]) if folder is not None else None
        if "pdf" in formats:
            result["pdf"] = make_pdf(structures, sections, stamp, path=f"{stem}.pdf" if stem else None)
        if "html" in formats:
            result["html"] = make_html(structures, result["figures"], stamp, title=report["name"], path=f"{stem}.html" if stem else None)
        results[report["name"]] = result
    return results


def run_file(path, folder=None, **kw):
    # run the reports in a settings file; uploaded files are also looked for beside it
    settings = rs.load(path)
    return run_reports(settings, folder=folder, files=kw.pop("files", None) or str(Path(path).resolve().parent), **kw)


def file_name(name):
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
