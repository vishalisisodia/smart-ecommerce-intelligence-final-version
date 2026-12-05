from config import RAW_DATA, PROCESSED_DATA

def test_folders_exist():
    assert RAW_DATA.is_dir()
    assert PROCESSED_DATA.is_dir()
