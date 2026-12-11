from domain.demo import PAIRS, TRACKS, examples


def seed(conn):
    with conn.cursor() as cursor:
        cursor.executemany("INSERT INTO caster_pairs(code,tread,spacing_cm) VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",PAIRS)
        cursor.executemany("INSERT INTO chalk_tracks(code,grade_milli,permitted_mm) VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",TRACKS)
        cursor.executemany("INSERT INTO board_frames(code,label,caster_pair) VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
                           [("FRAME-NORTH","北窗滚板","CASTER-R42"),("FRAME-INNER","内桌轻型滚板","CASTER-N36")])
        cursor.executemany(
            "INSERT INTO travel_examples(reference,caster_pair,track_code,speed,trim_setting,deviation_mm,calibration) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",examples(),
        )
