import os

def find_and_delete_empty_files():
    """
    Finds and deletes empty files in the current directory and its subdirectories.
    """
    for dirpath, _, filenames in os.walk('.'):
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            if os.path.getsize(filepath) == 0:
                print(f"Found empty file: {filepath}")
                while True:
                    response = input("Do you want to delete this file? (y/n): ").lower()
                    if response in ['y', 'n']:
                        break
                    print("Invalid input. Please enter 'y' or 'n'.")
                if response == 'y':
                    try:
                        os.remove(filepath)
                        print(f"Deleted: {filepath}")
                    except OSError as e:
                        print(f"Error deleting file {filepath}: {e}")

if __name__ == "__main__":
    find_and_delete_empty_files()
