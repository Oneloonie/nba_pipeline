# test_sqlite.py
from sqlalchemy import create_engine, MetaData, Table, Column, Integer

engine = create_engine("sqlite:///test.db", echo=True)
metadata = MetaData()

test = Table("test", metadata, Column("id", Integer, primary_key=True))

metadata.create_all(engine)
print("OK")
