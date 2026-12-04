"""Existing installations receive the indexes used by snapshot protection."""

from app.db import Database


def test_existing_database_receives_indexes_without_changing_history(tmp_path):
    database = Database(tmp_path)
    database.init()
    with database.connect() as db:
        db.execute("DROP INDEX history_entity")
        db.execute("DROP INDEX point_transactions_related")
        db.execute("INSERT INTO history(kind,entity_id,body) VALUES ('runs','example','{}')")
    database.init()
    database.init()
    with database.connect() as db:
        assert db.execute("SELECT entity_id FROM history").fetchone()[0] == "example"
        for table, index, predicate in (
            ("history", "history_entity", "kind='runs' AND entity_id='example'"),
            ("point_transactions", "point_transactions_related", "related_id='example'"),
        ):
            plan = db.execute(f"EXPLAIN QUERY PLAN SELECT 1 FROM {table} WHERE {predicate}")
            assert any(index in row[3] for row in plan)
