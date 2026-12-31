import tkinter as tk
from tkinter import ttk, Canvas
import threading
import network_utils
from radar_animation import draw_radar
from scanner_core import ScannerCore
from network_discovery_report_generator import NetworkDiscoveryReportGenerator


class NetworkDiscoveryScreen:
    """Network discovery screen with loading animation."""
    
    def __init__(self, root):
        self.root = root
        self.main_app = None
        self.is_loading = False
        self.loading_angle = 0
        
        self._setup_window()
        self._setup_styles()
        self._create_widgets()
    
    def _setup_window(self):
        """Configure the network discovery window."""
        self.root.title("Network Discovery Scanner - Developed by Arsalan Khan")
        self.root.geometry("850x700")
        self.root.configure(bg="#2b2b2b")
    
    def _setup_styles(self):
        """Configure ttk styles for the network discovery screen."""
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TFrame", background="#2b2b2b")
        style.configure("TLabel", background="#2b2b2b", foreground="#e0e0e0")
        style.configure("Header.TLabel", font=("Helvetica", 16, "bold"), foreground="#4a90e2")
        
        # Button styling
        style.configure("Action.TButton", 
                       font=("Helvetica", 12, "bold"), 
                       background="#4a90e2", 
                       foreground="white", 
                       padding=12,
                       borderwidth=0,
                       focuscolor='none',
                       relief="flat")
        style.map('Action.TButton', 
                 background=[('active', '#357abd'), ('pressed', '#2968a3')])
    
    def _create_widgets(self):
        """Create network discovery screen widgets."""
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Back button
        btn_back = ttk.Button(
            header_frame,
            text="← Back to Welcome",
            command=self.back_to_welcome,
            style="Action.TButton"
        )
        btn_back.pack(side=tk.LEFT)
        
        # Title
        title_label = ttk.Label(
            header_frame, 
            text="Network Discovery Scanner", 
            style="Header.TLabel"
        )
        title_label.pack(side=tk.LEFT, padx=(20, 0))

        # Loading and content frame
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Loading animation canvas
        self.canvas = Canvas(
            content_frame, 
            width=250, 
            height=250, 
            bg="#001100", 
            highlightthickness=0
        )
        self.canvas.pack(pady=30)

        # Loading text
        self.loading_label = ttk.Label(
            content_frame,
            text="Discovering Network...",
            font=("Helvetica", 14),
            foreground="#4a90e2",
            background="#2b2b2b"
        )
        self.loading_label.pack(pady=(0, 20))

        # Results frame (initially hidden)
        self.results_frame = ttk.Frame(content_frame)
        
        # Log display area (initially hidden)
        self.log_frame = ttk.Frame(content_frame)
        self.text_output = tk.Text(
            self.log_frame, 
            height=12, 
            width=80, 
            bg="#1e1e1e", 
            fg="#00ff00", 
            font=("Consolas", 10),
            insertbackground="#00ff00"
        )
        self.text_output.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Start discovery button
        self.btn_start = ttk.Button(
            content_frame,
            text="▶  Start Scan",
            command=self.start_discovery,
            style="Action.TButton"
        )
        self.btn_start.pack(pady=20)
    
    def start_discovery(self):
        """Start the network discovery process."""
        self.is_loading = True
        self.btn_start.pack_forget()
        self.loading_label.pack(pady=(0, 20))
        self.canvas.pack(pady=30)
        
        # Clear and show log frame
        self._clear_log()
        self.log_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Start loading animation
        self.animate_loading()
        
        # Start network discovery in background thread
        threading.Thread(target=self._perform_discovery, daemon=True).start()
    
    def _clear_log(self):
        """Clear the log display."""
        if hasattr(self, 'text_output'):
            self.text_output.delete(1.0, tk.END)
    
    def animate_loading(self):
        """Animate the radar scanner, one frame at a time."""
        if not self.is_loading:
            return

        draw_radar(self.canvas, self.loading_angle)

        # Advance the sweep and schedule the next frame
        self.loading_angle = (self.loading_angle + 3) % 360
        self.root.after(30, self.animate_loading)

    def _perform_discovery(self):
        """Perform the actual network discovery."""
        try:
            # Initialize scanner
            scanner_core = ScannerCore(log_callback=self._log_message)
            
            # Get local network information
            self._log_message("Detecting local network configuration...")
            local_ip, subnet_mask, network_cidr = network_utils.get_local_network_info()
            self._log_message(f"Local IP: {local_ip}")
            self._log_message(f"Subnet Mask: {subnet_mask}")
            self._log_message(f"Network Range: {network_cidr}")
            
            # Get network range for scanning
            target = network_utils.get_network_range(network_cidr)
            self._log_message(f"Scanning network: {target}")
            
            # Perform network discovery scan
            profile = "Network Discovery (Ping Scan)"
            
            # Start the actual scan
            scanner_core.start_scan(
                target=target,
                profile=profile,
                scan_finished_callback=lambda success, hosts: self._scan_finished(success, hosts, scanner_core)
            )
            
        except Exception as e:
            self.is_loading = False
            self.root.after(0, self._show_error, str(e))
    
    def _scan_finished(self, success, hosts, scanner_core):
        """Handle scan completion."""
        self.is_loading = False
        if success:
            self.root.after(0, self._show_results, scanner_core)
        else:
            self.root.after(0, self._show_error, "Network scan failed")
    
    def _log_message(self, message):
        """Log discovery messages to UI display."""
        if hasattr(self, 'text_output'):
            self.text_output.insert(tk.END, message + "\n")
            self.text_output.see(tk.END)
            self.root.update_idletasks()  # Update UI immediately
        else:
            print(f"[Discovery] {message}")  # Fallback to console if UI not ready
    
    def _show_results(self, scanner_core):
        """Show discovery results."""
        # Hide loading elements
        self.canvas.pack_forget()
        self.loading_label.pack_forget()
        
        # Show log frame with scan results
        self.log_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Show results
        self.results_frame.pack(fill=tk.BOTH, expand=True, pady=20)
        
        # Create results display
        results_label = ttk.Label(
            self.results_frame,
            text="🎉  Scan Complete!",
            font=("Helvetica", 16, "bold"),
            foreground="#27ae60",
            background="#2b2b2b"
        )
        results_label.pack(pady=10)
        
        # Add report button
        btn_report = ttk.Button(
            self.results_frame,
            text="📄 Generate Report",
            command=lambda: self.generate_report(scanner_core),
            style="Action.TButton"
        )
        btn_report.pack(pady=10)
    
    def _show_error(self, error_message):
        """Show discovery error."""
        self.canvas.pack_forget()
        self.loading_label.pack_forget()
        
        error_label = ttk.Label(
            self.results_frame,
            text=f"❌  Scan Failed: {error_message}",
            font=("Helvetica", 12),
            foreground="#e74c3c",
            background="#2b2b2b"
        )
        error_label.pack(pady=20)
    
    def generate_report(self, scanner_core):
        """Generate HTML report from scan results using separate report generator."""
        try:
            # Get the network information that was used for scanning
            local_ip, subnet_mask, network_cidr = network_utils.get_local_network_info()
            target = network_utils.get_network_range(network_cidr)
            scanner_name = "Network Discovery Scanner"
            scan_profile = "Network Discovery (Ping Scan)"
            
            # Use the separate network discovery report generator
            report_generator = NetworkDiscoveryReportGenerator(scanner_core.get_scanner())
            report_generator.generate_html_report(target, scanner_name, scan_profile, open_in_browser=True)
            
        except Exception as e:
            print(f"Network Discovery report generation failed: {e}")
    
        
    def back_to_welcome(self):
        """Return to welcome screen."""
        from welcome_screen import WelcomeScreen
        
        self._clear_screen()
        WelcomeScreen(self.root)
    
    def _clear_screen(self):
        """Clear all widgets from the screen."""
        for widget in self.root.winfo_children():
            widget.destroy()
