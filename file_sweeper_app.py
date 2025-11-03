import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading

class FileSweeperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("File Sweeper")
        self.root.geometry("800x600")
        self.file_paths = []  # Store full file paths separately

        # --- Frames ---
        top_frame = ttk.Frame(self.root, padding="10")
        top_frame.pack(fill=tk.X)

        middle_frame = ttk.Frame(self.root, padding="10")
        middle_frame.pack(fill=tk.BOTH, expand=True)

        bottom_frame = ttk.Frame(self.root, padding="10")
        bottom_frame.pack(fill=tk.X)

        # --- Top Frame Widgets ---
        self.scan_button = ttk.Button(top_frame, text="Scan Directory", command=self.start_scan_thread)
        self.scan_button.pack(side=tk.LEFT, padx=(0, 10))

        self.status_label = ttk.Label(top_frame, text="Select a directory to scan.")
        self.status_label.pack(side=tk.LEFT)

        # --- Middle Frame Widgets (File List) ---
        self.file_list_box = tk.Listbox(middle_frame, selectmode=tk.EXTENDED)
        self.file_list_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(middle_frame, orient=tk.VERTICAL, command=self.file_list_box.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.file_list_box.config(yscrollcommand=scrollbar.set)

        # --- Bottom Frame Widgets ---
        self.delete_button = ttk.Button(bottom_frame, text="Delete Selected Files", command=self.delete_selected_files)
        self.delete_button.pack(side=tk.LEFT)

        self.quit_button = ttk.Button(bottom_frame, text="Quit", command=self.root.quit)
        self.quit_button.pack(side=tk.RIGHT)

    def start_scan_thread(self):
        directory = filedialog.askdirectory()
        if not directory:
            return

        self.scan_button.config(state=tk.DISABLED)
        self.status_label.config(text=f"Scanning {directory}...")
        self.file_list_box.delete(0, tk.END)
        self.file_paths.clear()

        # Run the scan in a separate thread to keep the GUI responsive
        self.scan_thread = threading.Thread(target=self.scan_directory_worker, args=(directory,), daemon=True)
        self.scan_thread.start()
        self.root.after(100, self.check_scan_thread)

    def scan_directory_worker(self, directory):
        self.scan_results = []
        try:
            for dirpath, _, filenames in os.walk(directory):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    try:
                        filesize = os.path.getsize(filepath)
                        self.scan_results.append((filepath, filesize))
                    except OSError:
                        pass
        except Exception as e:
            self.scan_error = e

    def check_scan_thread(self):
        if self.scan_thread.is_alive():
            self.root.after(100, self.check_scan_thread)
        else:
            if hasattr(self, 'scan_error'):
                messagebox.showerror("Error", f"An error occurred during scanning: {self.scan_error}")
                self.status_label.config(text="Scan failed.")
                del self.scan_error
            else:
                self.populate_listbox()
                self.status_label.config(text="Scan complete.")
            self.scan_button.config(state=tk.NORMAL)

    def populate_listbox(self):
        for filepath, filesize in self.scan_results:
            self.file_paths.append(filepath)
            self.file_list_box.insert(tk.END, f"{filepath} - {filesize} bytes")

    def delete_selected_files(self):
        selected_indices = self.file_list_box.curselection()
        if not selected_indices:
            messagebox.showwarning("No Selection", "Please select files to delete.")
            return

        # Get the actual file paths from our internal list using the indices
        file_paths_to_delete = [self.file_paths[i] for i in selected_indices]

        confirm = messagebox.askyesno("Confirm Deletion", f"Are you sure you want to permanently delete {len(file_paths_to_delete)} files?")

        if confirm:
            deleted_count = 0
            error_messages = []
            for file_path in file_paths_to_delete:
                try:
                    os.remove(file_path)
                    deleted_count += 1
                except OSError as e:
                    error_messages.append(f"Error deleting {file_path}: {e}")

            if error_messages:
                messagebox.showerror("Deletion Error", "\n".join(error_messages))

            messagebox.showinfo("Success", f"Successfully deleted {deleted_count} files.")

            # Remove deleted items from the listbox and our internal list
            # Iterate backwards to avoid index shifting issues
            for index in sorted(selected_indices, reverse=True):
                self.file_list_box.delete(index)
                del self.file_paths[index]

if __name__ == "__main__":
    root = tk.Tk()
    app = FileSweeperApp(root)
    root.mainloop()
