"""ScamSanket project launcher. Python 3.10+ with no external packages."""
import argparse
import getpass
import os
from pathlib import Path
import sys
sys.dont_write_bytecode = True
import unittest
import warnings
import webbrowser
from src import brain,evidence,measure,search,server

ROOT=measure.ROOT
PUBLIC=["README.md",".gitignore",".env.example","requirements.txt","main.py","Start ScamSanket.cmd",
    "src/__init__.py","src/catalogue.py","src/brain.py","src/search.py","src/measure.py","src/evidence.py","src/server.py",
    "src/index.html","src/styles.css","src/app.js","src/insights.js","evaluation/cases.tsv","evaluation/test_scamsanket.py",
    "diagnose.py","evaluation/test_safety.py","evaluation/test_demo.py",
    "evaluation/keyword.csv","evaluation/metrics.json",
    "screenshots/check.png","screenshots/comparison.png","screenshots/evidence.png"]


def stage(key, live):
    """Create a fresh numbered folder from an allowlist. Do not include local settings."""
    base=ROOT/"dist"
    base.mkdir(exist_ok=True)
    n=1
    while (base/("ScamSanket-%02d"%n)).exists():
        n+=1
    folder=base/("ScamSanket-%02d"%n)
    files={}
    for rel in PUBLIC+(["evaluation/param2.csv"] + (["evaluation/rankings.json"] if (measure.OUT/"rankings.json").is_file() else []) if live else []):
        file=ROOT/rel
        if not file.is_file() or not file.resolve().is_relative_to(ROOT):
            raise ValueError("Check required file "+rel)
        content=file.read_bytes()
        if key and key.encode() in content:
            raise ValueError("Possible credential found in "+rel+". No folder was prepared.")
        if rel==".env.example" and any(line.split("=",1)[-1].strip() for line in content.decode().splitlines() if line):
            raise ValueError(".env.example must contain only blank settings.")
        files[rel]=content
    for rel,content in files.items():
        p=folder/rel
        p.parent.mkdir(exist_ok=True,parents=True)
        p.write_bytes(content)
    return folder


def tests():
    suite=unittest.defaultTestLoader.discover(str(ROOT/"evaluation"),pattern="test_*.py")
    return suite.countTestCases()>0 and unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful()


def get_key():
    print("Endpoint:",brain.ENDPOINT)
    print("Model:",brain.MODEL)
    print("Check this exact URL against your OWN team email before sending any key.")
    key=os.environ.get("BHARATGEN_API_KEY","").strip()
    if not key:
        if not sys.stdin.isatty():
            raise ValueError("No interactive terminal. Supply BHARATGEN_API_KEY locally.")
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            try:
                key=getpass.getpass("If the URL matches, enter your key (hidden), then Enter. Blank cancels: ").strip()
            except getpass.GetPassWarning:
                raise ValueError("Cannot hide input. Use a local interactive terminal.") from None
    if not key or not key.isascii() or not key.isprintable() or ' ' in key:
        raise ValueError("Key missing or invalid. Paste only the key, without quotes or the word Bearer.")
    return key


def main():
    p=argparse.ArgumentParser(description="ScamSanket | Scam awareness for Indian families")
    p.add_argument("mode",nargs="?",choices=["live","offline","test","baseline","evaluate","capture","present"])
    p.add_argument("--no-browser",action="store_true")
    p.add_argument("--port",type=int,default=8765)
    args=p.parse_args()
    mode=args.mode
    if mode is None:
        print("\nScamSanket | Recognise the warning signs, in your own language\n")
        print("1  Live Param 2 + evaluate + prepare upload folder + open app")
        print("2  Offline Keyword + Recorded Demonstration")
        print("3  Offline unit tests only")
        print("4  Live Param 2 search + saved evaluation (no benchmark rerun)")
        mode={"1":"live","2":"offline","3":"test","4":"present"}.get(input("Choose 1, 2, 3 or 4: ").strip())
        if not mode:
            raise ValueError("No mode selected.")
    if not tests():
        return 1
    if mode=="test":
        return 0
    if mode=="capture":
        print("ScamSanket will embed eight public guides and eight fictional examples only.")
        evidence.capture(search.Engine(get_key()))
        return 0
    live=mode in ("live","evaluate","present")
    key=get_key() if live else ""
    engine=search.Engine(key)
    print("Comparing with keyword search...")
    records={"keyword":measure.run_method(engine,"keyword")}
    if mode=="present":
        report=evidence.available()
        if not report:
            raise ValueError("No matching evidence. Run evaluate to regenerate it.")
        engine.metrics=report["metrics"]
        engine.gates={k:v["gate"] for k,v in engine.metrics.items()}
        print("Using saved evaluation. The first confirmed live search builds the index.")
    elif live:
        print("Running Param 2 on the public guide summaries and 60 fictional cases. Please wait.",flush=True)
        scores={}
        records["param2"]=measure.run_method(engine,"param2",public_scores=scores)
        evidence.save_ranks(scores,len(engine.docs[0]))
    # An offline rehearsal should not overwrite a successful live run.
    if mode!="present" and (live or not (measure.OUT/"param2.csv").exists()):
        measure.write_results(engine,records)
    if live:
        print("Live Param 2" + (" | Saved evaluation" if mode=="present" else " | New evaluation"))
        print(measure.summary(engine.metrics))
    else:
        saved=evidence.available()
        print("Offline Keyword | No text sent to BharatGen.")
        if saved:
            print("Saved evaluation | Param 2 results are from the recorded benchmark.")
            print(measure.summary({"keyword":engine.metrics["keyword"],"param2":saved["metrics"]["param2"]}))
            if saved.get("captured") and mode=="offline":
                print("Recorded Demonstration | Open Why Param 2? to explore saved scores.")
        else:
            print(measure.summary(engine.metrics))
    if live and mode!="present":
        folder=stage(key,True)
        print("\nReview the contents of this NEW folder before uploading to your public GitHub repository:")
        print(folder)
        print("No files have been uploaded. Read README.md for the results and submission guide.")
    if mode in ("baseline","evaluate"):
        return 0
    with server.make_server(engine,args.port) as httpd:
        url=f"http://127.0.0.1:{httpd.server_port}/"
        print("ScamSanket is running at",url,flush=True)
        print("Leave this window open. Press Ctrl+C to stop.",flush=True)
        if not args.no_browser:
            try:
                webbrowser.open(url)
            except webbrowser.Error:
                print("Open the URL above manually.")
        httpd.serve_forever()


if __name__=="__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nStopped.")
    except brain.ModelError as err:
        print("Live evaluation stopped.",err)
        print("No new live result or upload folder was created. For network errors run py -3 diagnose.py. For offline practice use option 2.")
        sys.exit(1)
    except (EOFError,OSError,ValueError) as err:
        print("Stopped:",err)
        print("Check access to the folder. If the port is busy use: python main.py offline --port 8766")
        sys.exit(1)
