"""Queue count for writing tasks in a wholly synthetic placement database."""
import json, os, sys, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory(prefix="olimp-placement-queue-") as work:
    os.environ["DATA_DIR"]=work
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"server"))
    import server
    server.init_db()
    examples = [
        {"finished":True,"writing":{"text":"A child fixture essay."},"review":{"writing":{}}},
        {"finished":True,"writing":{"text":"Another fixture essay."},"review":{"writing":{"c":3,"o":3,"l":3}}},
        {"finished":True,"writing":{"skipped":True,"text":""}},
        {"finished":False,"writing":{"text":"Working draft"}},
    ]
    with server.db() as con:
        for i,row in enumerate(examples):
            con.execute("INSERT INTO placement (id,created,updated,data) VALUES (?,?,?,?)",(str(i),i,i,json.dumps(row)))
    assert server.placement_pending_count()==1
    examples[0]["review"]["writing"]={"c":4,"o":2,"l":3}
    with server.db() as con:
        con.execute("UPDATE placement SET data=? WHERE id=?",(json.dumps(examples[0]),"0"))
    assert server.placement_pending_count()==0
    print("REZULTAT: compunerile nenotate apar în coadă și dispar după evaluare")
