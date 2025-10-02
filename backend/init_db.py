from db import init_db, load_csv_data, import_pretrained_images

if __name__ == "__main__":
    init_db()
    load_csv_data()
    import_pretrained_images()