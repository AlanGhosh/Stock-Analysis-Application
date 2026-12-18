import shutil
import pathlib

SOURCES = [
    r"C:\Users\ajgho\Stocks Program\CSV\Alerts.csv",
    r"C:\Users\ajgho\Stocks Program\CSV\DailyReport.csv",
    r"C:\Users\ajgho\Stocks Program\CSV\DataDump.csv",
    r"C:\Users\ajgho\Stocks Program\CSV\Info.csv",
    r"C:\Users\ajgho\Stocks Program\CSV\Ratings.csv"
]

TARGETS = [
    r"C:\Users\ajgho\OneDrive\Stocks\CSV\Alerts.csv",
    r"C:\Users\ajgho\OneDrive\Stocks\CSV\DailyReport.csv",
    r"C:\Users\ajgho\OneDrive\Stocks\CSV\DataDump.csv",
    r"C:\Users\ajgho\OneDrive\Stocks\CSV\Info.csv",
    r"C:\Users\ajgho\OneDrive\Stocks\CSV\Ratings.csv"
]




def load(source_list, target_list):
    """
    Copies files from source_list to target_list.
    Both inputs should be arrays of strings or Path objects.
    """
    # Check to make sure the arrays are the same length before starting
    if len(source_list) != len(target_list):
        print(" Error: The number of sources does not match the number of targets.")
        return

    for src, dst in zip(source_list, target_list):
        src_path = pathlib.Path(src)
        dst_path = pathlib.Path(dst)

        if src_path.exists():
            try:
                # Ensure the destination folder exists
                dst_path.parent.mkdir(parents=True, exist_ok=True)
                
                # copy2 replaces the file and keeps metadata
                shutil.copy2(src_path, dst_path)
                print(f" Synced: {src_path.name} -> {dst_path.parent.name}")
            except Exception as e:
                print(f" Failed to sync {src_path.name}: {e}")
        else:
            print(f" Source missing: {src_path}")

# This triggers the function using your arrays when you run the file directly
if __name__ == "__main__":
    print("Starting file sync...")
    load(SOURCES, TARGETS)
    print("Done.")