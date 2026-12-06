"""An explicitly retried attempt is journaled only once."""
import os, sys, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory(prefix="olimp-check-once-") as work:
    os.environ["DATA_DIR"]=work
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"server"))
    import server
    server.init_db()
    args=("f1",0,"o",0,"5",False)
    twice="fixture-duplicate-0001"
    server.record_check(*args,attempt=twice)
    server.record_check(*args,attempt=twice)
    server.record_check(*args,attempt="fixture-new-try-0002")
    with server.db() as con:
        assert con.execute("SELECT tries FROM checks").fetchone()==(2,)
        assert con.execute("SELECT count(*) FROM events WHERE kind='check'").fetchone()==(2,)
    print("REZULTAT: aceeași încercare nu este înregistrată de două ori")
