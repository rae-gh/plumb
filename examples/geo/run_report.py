#! /usr/bin/env python
# 2026-12-13	ralcraft	Run the reports in a PLUMB settings file to PDF and HTML
# 2026-12-13	ralcraft	Uses run_file, so uploaded files are found beside the settings
from plumb.report import run_file


def main(settings_file, folder, names=None):
    # uploaded structures are read from their set's folder, or from beside the settings file
    results = run_file(settings_file, folder=folder, names=names)
    for name, r in results.items():
        print(f"{name}: {', '.join(r['structures'])}")
        for title, figs in r["figures"]:
            print(f"  {title}: {len(figs)} figures")
    return results


###################################################################
# CLI
###################################################################
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run PLUMB reports from a settings file")
    parser.add_argument("settings", help="settings JSON, e.g. report_settings.json")
    parser.add_argument("--folder", default=".", help="where the PDF and HTML files are written")
    parser.add_argument("--report", action="append", help="only this report (can be repeated)")
    args = parser.parse_args()
    main(args.settings, args.folder, args.report)
