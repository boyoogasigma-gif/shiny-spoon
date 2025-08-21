import tkinter as tk
from playwright.sync_api import sync_playwright
import threading

class AgentApp:
    def __init__(self, root):
        self.root = root
        root.title("AI Agent")

        self.log_text = tk.Text(root, height=20, width=80)
        self.log_text.pack(pady=10, padx=10)

        self.entry_bar = tk.Entry(root, width=80)
        self.entry_bar.pack(pady=10, padx=10)
        self.entry_bar.bind("<Return>", self.process_task)

        # Playwright setup in a separate thread to avoid blocking the GUI
        threading.Thread(target=self.setup_playwright, daemon=True).start()

    def setup_playwright(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False)
        self.page = self.browser.new_page()
        self.log("Playwright setup complete.")

    def log(self, message):
        # Helper to log messages to the text widget
        self.log_text.insert(tk.END, f"{message}\n")

    def process_task(self, event):
        task = self.entry_bar.get()
        self.log(f"User: {task}")
        self.entry_bar.delete(0, tk.END)

        if task.lower().startswith("navigate to "):
            url = task[len("navigate to "):]
            self.navigate(url)
        elif task.lower().startswith("type "):
            self.handle_type_command(task)
        elif task.lower().startswith("click "):
            self.handle_click_command(task)
        else:
            self.log("Agent: I can navigate, type, or click. Use 'navigate to <url>', 'type \"<text>\" in \"<selector>\"', or 'click \"<selector>\"'.")

    def handle_type_command(self, task):
        try:
            # Basic parsing, could be improved with regex
            parts = task.split('"')
            text_to_type = parts[1]
            selector = parts[3]
            self.type_in_element(selector, text_to_type)
        except IndexError:
            self.log("Agent: Invalid type command. Use 'type \"<text>\" in \"<selector>\"'.")

    def handle_click_command(self, task):
        try:
            # Basic parsing
            selector = task.split('"')[1]
            self.click_element(selector)
        except IndexError:
            self.log("Agent: Invalid click command. Use 'click \"<selector>\"'.")

    def type_in_element(self, selector, text):
        if not hasattr(self, 'page'):
            self.log("Agent: Browser is not ready yet.")
            return
        try:
            self.log(f"Agent: Typing '{text}' in '{selector}'...")
            self.page.locator(selector).fill(text)
            self.log(f"Agent: Successfully typed in '{selector}'.")
        except Exception as e:
            self.log(f"Agent: Error typing in '{selector}': {e}")

    def click_element(self, selector):
        if not hasattr(self, 'page'):
            self.log("Agent: Browser is not ready yet.")
            return
        try:
            self.log(f"Agent: Clicking on '{selector}'...")
            self.page.locator(selector).click()
            self.log(f"Agent: Successfully clicked on '{selector}'.")
            self.root.after(2000, self.update_browser_info) # Give page time to load
        except Exception as e:
            self.log(f"Agent: Error clicking on '{selector}': {e}")

    def navigate(self, url):
        if not hasattr(self, 'page'):
            self.log("Agent: Browser is not ready yet.")
            return
        try:
            self.log(f"Agent: Navigating to {url}...")
            self.page.goto(url)
            self.root.after(0, self.update_browser_info)
        except Exception as e:
            self.log(f"Agent: Error navigating to {url}: {e}")

    def update_browser_info(self):
        if not hasattr(self, 'page'):
            return

        title = self.page.title()
        url = self.page.url
        self.log(f"Agent: Now on page '{title}' at {url}")

if __name__ == "__main__":
    root = tk.Tk()
    app = AgentApp(root)
    root.mainloop()
