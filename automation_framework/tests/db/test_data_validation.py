def test_db_consistency(sqlite_pipeline_db):
    cursor = sqlite_pipeline_db.cursor()
    cursor.execute(
        """
        INSERT INTO target_users (id, name, status)
        SELECT id, name, CASE WHEN active = 1 THEN 'enabled' ELSE 'disabled' END
        FROM source_users
        """
    )
    sqlite_pipeline_db.commit()

    cursor.execute("SELECT COUNT(*) FROM source_users")
    source_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM target_users")
    target_count = cursor.fetchone()[0]

    assert source_count == target_count


def test_etl_status_transformation(sqlite_pipeline_db):
    cursor = sqlite_pipeline_db.cursor()
    cursor.execute(
        """
        INSERT INTO target_users (id, name, status)
        SELECT id, name, CASE WHEN active = 1 THEN 'enabled' ELSE 'disabled' END
        FROM source_users
        """
    )
    sqlite_pipeline_db.commit()
    cursor.execute("SELECT name, status FROM target_users ORDER BY id")
    assert cursor.fetchall() == [
        ("Ada", "enabled"),
        ("Linus", "enabled"),
        ("Grace", "disabled"),
    ]
