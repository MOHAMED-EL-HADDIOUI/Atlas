"""Postgres logical-decoding source info (Debezium connector config generator)."""
def debezium_config(host, db, user, slot="atlas_slot", server="atlas_pg"):
    return {"connector.class": "io.debezium.connector.postgresql.PostgresConnector",
      "database.hostname": host, "database.dbname": db, "database.user": user,
      "slot.name": slot, "topic.prefix": server, "plugin.name": "pgoutput"}
