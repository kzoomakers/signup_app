#!/usr/bin/env python3
import tkinter as tk
from tkinter import messagebox
import subprocess
import os
import sys
import webbrowser
import time
import threading
import random

# Set macOS dock name before Tk initializes
if sys.platform == 'darwin':
    try:
        from Foundation import NSBundle
        bundle = NSBundle.mainBundle()
        if bundle:
            info = bundle.localizedInfoDictionary() or bundle.infoDictionary()
            if info:
                info['CFBundleName'] = 'KMWaiver'
    except ImportError:
        pass  # PyObjC not installed

# Configuration
SCANS_DIR = "scans"
SCAN_IMAGE_NAME = "scan.jpg"
INITIAL_IMAGE_NAME = "image.jpg"
SCANNER_DISPLAY_IMAGE = "scanner.png"
LOGO_IMAGE_NAME = "logo.png"

# Theme Configuration
THEME_BG = "#1a1a2e"  # Dark blue/black
THEME_FG = "#ffffff"  # White text
BTN_FG = "#000000"    # Black text for better readability on light buttons

def run_gui():
    # className sets WM_CLASS on Linux for taskbar/dock name
    root = tk.Tk(className='KMWaiver')
    root.title("KMWaiver")
    root.geometry("500x700")
    root.configure(bg=THEME_BG)
    
    # Set window/dock icon
    try:
        from PIL import Image, ImageTk
        if os.path.exists("title.png"):
            icon_img = Image.open("title.png")
            icon_photo = ImageTk.PhotoImage(icon_img)
            root.iconphoto(True, icon_photo)
            # Keep a reference to prevent garbage collection
            root._icon_photo = icon_photo
    except Exception as e:
        print(f"Could not set window icon: {e}")

    # --- Realistic Snowflake Effect (inspired by WebGL shader approach) ---
    canvas = tk.Canvas(root, bg=THEME_BG, highlightthickness=0)
    canvas.place(x=0, y=0, relwidth=1, relheight=1)
    
    # Wind simulation with easing (like the shader code)
    wind = {
        'current': 10,
        'force': 10.1,
        'target': 13.1,
        'min': 0.1,
        'max': 0.25,
        'easing': 0.005,
        'accumulated': 0  # Accumulated wind offset
    }
    
    # Snowflake storage with physics properties
    snowflakes = []
    snow_time = [0]  # Use list for mutable reference in nested function
    snow_enabled = [True]  # Toggle state for snowflake effect
    
    def create_snowflakes():
        """Create snowflakes with 3D-like properties for realistic motion.
        Based off https://codepen.io/han-haekon/pen/BaemOeo
        """
        num_flakes = 120  # More snowflakes for density
        
        for _ in range(num_flakes):
            # Depth determines size and speed (z-axis simulation: 0=far, 1=near)
            depth = random.random()
            
            # Properties based on depth (farther = smaller, slower, more transparent)
            base_size = 2 + depth * 6  # Size 2-8 based on depth
            fall_speed = 0.5 + depth * 2.5  # Fall speed 0.5-3 based on depth
            alpha = 0.15 + depth * 0.35  # Alpha 0.15-0.5 based on depth
            
            # Convert alpha to hex gray for fill color (simulates transparency on dark bg)
            gray_val = int(80 + alpha * 175)  # Range 80-255
            color = f'#{gray_val:02x}{gray_val:02x}{gray_val:02x}'
            
            x = random.uniform(0, 500)
            y = random.uniform(-100, 700)  # Start some above screen
            
            # Create the snowflake visual
            half_size = base_size / 2
            item = canvas.create_oval(
                x - half_size, y - half_size,
                x + half_size, y + half_size,
                fill=color, outline=""
            )
            
            snowflakes.append({
                'id': item,
                'x': x,
                'y': y,
                'depth': depth,
                'size': base_size,
                'fall_speed': fall_speed,
                'wind_speed': 0.5 + random.random() * 1.5,  # How much wind affects this flake
                'sway_speed': random.uniform(0.5, 2.0),  # Sinusoid oscillation speed
                'sway_amount': random.uniform(5, 25) * (0.5 + depth * 0.5),  # Sway amplitude
                'sway_phase': random.uniform(0, 6.28),  # Random starting phase
                'rotation_phase': random.uniform(0, 6.28),
                'color': color
            })

    def animate_snow():
        """Animate snowflakes with wind, gravity, and sinusoidal sway."""
        import math
        
        # Hide or show snowflakes based on toggle state
        for flake in snowflakes:
            if snow_enabled[0]:
                canvas.itemconfigure(flake['id'], state='normal')
            else:
                canvas.itemconfigure(flake['id'], state='hidden')
        
        # Skip animation calculations if disabled
        if not snow_enabled[0]:
            root.after(50, animate_snow)
            return
        
        w = root.winfo_width() or 500
        h = root.winfo_height() or 700
        
        dt = 0.05  # Time step (matches 50ms interval)
        snow_time[0] += dt
        t = snow_time[0]
        
        # Update wind with easing (like the shader's onUpdate)
        wind['force'] += (wind['target'] - wind['force']) * wind['easing']
        wind['accumulated'] += wind['force'] * dt * 60  # Scale for visible effect
        
        # Occasionally change wind target (random gusts)
        if random.random() > 0.995:
            wind['target'] = (
                wind['min'] + random.random() * (wind['max'] - wind['min'])
            ) * (1 if random.random() > 0.5 else -1)
        
        for flake in snowflakes:
            # Calculate new position with physics
            
            # Vertical: gravity-based fall
            flake['y'] += flake['fall_speed'] * 1.5
            
            # Horizontal: wind + sinusoidal sway
            wind_offset = wind['accumulated'] * flake['wind_speed'] * 0.3
            sway_offset = math.sin(t * flake['sway_speed'] + flake['sway_phase']) * flake['sway_amount'] * 0.1
            
            new_x = flake['x'] + wind_offset + sway_offset
            
            # Wrap horizontally (modulo behavior like shader)
            while new_x > w + 50:
                new_x -= w + 100
            while new_x < -50:
                new_x += w + 100
            
            # Wrap vertically when off bottom
            if flake['y'] > h + flake['size']:
                flake['y'] = -flake['size'] - random.uniform(0, 50)
                flake['x'] = random.uniform(-50, w + 50)
                new_x = flake['x'] + wind_offset + sway_offset
            
            # Update canvas position
            half_size = flake['size'] / 2
            display_x = new_x
            display_y = flake['y']
            
            canvas.coords(
                flake['id'],
                display_x - half_size, display_y - half_size,
                display_x + half_size, display_y + half_size
            )
        
        root.after(50, animate_snow)

    create_snowflakes()
    animate_snow()
    
    # Image persistence to prevent GC
    current_images = []
    animated_buttons = []  # Storage for animated button frames and references

    def clear_window():
        canvas.delete("ui")
        canvas.delete("snow_toggle")  # Remove snow toggle button
        canvas.delete("credit_text")  # Remove credit text
        # Destroy widgets embedded in canvas (windows)
        for widget in root.winfo_children():
            if widget != canvas:
                widget.destroy()
        current_images.clear()
        animated_buttons.clear()  # Clear animated button references

    # UI Construction Helpers (placing items on canvas for transparency)
    
    def draw_logo(y):
        try:
            from PIL import Image, ImageTk
            if os.path.exists(LOGO_IMAGE_NAME):
                img = Image.open(LOGO_IMAGE_NAME)
                base_width = 200
                w_percent = (base_width / float(img.size[0]))
                h_size = int((float(img.size[1]) * float(w_percent)))
                img = img.resize((base_width, h_size), Image.Resampling.LANCZOS)
                
                photo = ImageTk.PhotoImage(img)
                current_images.append(photo) # Keep reference
                canvas.create_image(250, y + h_size//2, image=photo, tag="ui")
                return y + h_size + 20
        except Exception as e:
            print(f"Logo error: {e}")
        return y

    def draw_text(y, text, size=14, color="white"):
        tid = canvas.create_text(250, y, text=text, font=("Arial", size), fill=color, tag="ui", width=450, justify="center", anchor="n")
        bbox = canvas.bbox(tid)
        h = (bbox[3] - bbox[1]) if bbox else 30
        return y + h + 20

    def draw_button(y, text, command, text_color=None):
        if text_color is None:
            text_color = BTN_FG
            
        btn = tk.Button(root, text=text, command=command, font=("Arial", 12), fg=text_color)
        # Try to clean up button look on macOS
        try:
             btn.configure(highlightbackground=THEME_BG)
        except: 
             pass
        
        canvas.create_window(250, y, window=btn, tag="ui", anchor="n")
        return y + 50

    def draw_animated_button(y, text, command, gif_path, text_color=None, gif_size=(32, 32)):
        """Draw a button with an animated GIF above the text."""
        if text_color is None:
            text_color = BTN_FG
        
        frames = []
        btn = None
        
        try:
            from PIL import Image, ImageTk, ImageSequence
            if os.path.exists(gif_path):
                im = Image.open(gif_path)
                # Load all frames and resize them
                for frame in ImageSequence.Iterator(im):
                    resized = frame.copy().resize(gif_size, Image.Resampling.LANCZOS)
                    frames.append(ImageTk.PhotoImage(resized))
                
                if frames:
                    # Keep references to prevent garbage collection
                    current_images.extend(frames)
                    
                    # Create button with image above text (compound="top")
                    btn = tk.Button(
                        root, 
                        text=text, 
                        command=command, 
                        font=("Arial", 12), 
                        fg=text_color,
                        image=frames[0],
                        compound="top"  # Image above text
                    )
                    
                    # Store button and frames for animation
                    button_data = {'btn': btn, 'frames': frames, 'frame_index': 0}
                    animated_buttons.append(button_data)
                    
                    # Animation function for this button
                    def animate_button(data=button_data):
                        try:
                            if data['btn'].winfo_exists():
                                data['frame_index'] = (data['frame_index'] + 1) % len(data['frames'])
                                data['btn'].configure(image=data['frames'][data['frame_index']])
                                root.after(100, lambda: animate_button(data))
                        except Exception:
                            pass
                    
                    # Start animation
                    root.after(100, lambda: animate_button(button_data))
                    
        except Exception as e:
            print(f"Error loading animated button GIF: {e}")
        
        # Fallback to regular button if GIF loading failed
        if btn is None:
            btn = tk.Button(root, text=text, command=command, font=("Arial", 12), fg=text_color)
        
        # Try to clean up button look on macOS
        try:
            btn.configure(highlightbackground=THEME_BG)
        except: 
            pass
        
        canvas.create_window(250, y, window=btn, tag="ui", anchor="n")
        # Return more height to account for the GIF
        return y + 70 if frames else y + 50

    # Snowflake toggle button image reference
    snow_toggle_image = [None]
    snow_toggle_id = [None]
    snow_toggle_text_id = [None]
    
    # Credit text reference
    credit_text_id = [None]

    def get_toggle_text():
        """Return the appropriate toggle text based on current state."""
        return "Toggle snow off" if snow_enabled[0] else "Toggle snow on"

    def toggle_snow():
        """Toggle the snowflake effect on/off."""
        snow_enabled[0] = not snow_enabled[0]
        # Update the toggle text
        if snow_toggle_text_id[0]:
            try:
                canvas.itemconfig(snow_toggle_text_id[0], text=get_toggle_text())
            except:
                pass

    def draw_snow_toggle():
        """Draw the 50x50 snowflake toggle button at the bottom of the window."""
        try:
            from PIL import Image, ImageTk
            if os.path.exists("snowflake.gif"):
                img = Image.open("snowflake.gif")
                # Resize to 50x50
                img = img.resize((50, 50), Image.Resampling.LANCZOS)
                
                photo = ImageTk.PhotoImage(img)
                snow_toggle_image[0] = photo  # Keep reference
                
                # Position at bottom center of window
                w = root.winfo_width() or 500
                h = root.winfo_height() or 700
                
                # Create clickable image at bottom
                snow_toggle_id[0] = canvas.create_image(
                    w // 2, h - 50, 
                    image=photo, 
                    tag="snow_toggle",
                    anchor="center"
                )
                
                # Create text label below the snowflake
                snow_toggle_text_id[0] = canvas.create_text(
                    w // 2, h - 15,
                    text=get_toggle_text(),
                    font=("Arial", 10),
                    fill="white",
                    tag="snow_toggle",
                    anchor="center"
                )
                
                # Bind click event to toggle snow (both image and text)
                canvas.tag_bind(snow_toggle_id[0], "<Button-1>", lambda e: toggle_snow())
                canvas.tag_bind(snow_toggle_text_id[0], "<Button-1>", lambda e: toggle_snow())
                
                # Update position when window resizes
                def update_toggle_position(event=None):
                    if snow_toggle_id[0]:
                        try:
                            canvas.coords(snow_toggle_id[0], root.winfo_width() // 2, root.winfo_height() - 50)
                        except:
                            pass
                    if snow_toggle_text_id[0]:
                        try:
                            canvas.coords(snow_toggle_text_id[0], root.winfo_width() // 2, root.winfo_height() - 15)
                        except:
                            pass
                
                root.bind("<Configure>", update_toggle_position)
                
        except Exception as e:
            print(f"Snowflake toggle error: {e}")

    def draw_credit_text():
        """Draw the 'Made by Jon K.' credit text at the bottom right of the window."""
        # Remove existing credit text if any
        canvas.delete("credit_text")
        
        w = root.winfo_width() or 500
        h = root.winfo_height() or 700
        
        # Position at bottom right with some padding
        credit_text_id[0] = canvas.create_text(
            w - 10, h - 15,
            text="Code by Jon Kelley\nCopywritten 2026",
            font=("Arial", 10),
            fill="white",
            tag="credit_text",
            anchor="e"  # Anchor to the right (east)
        )
        
        # Update position when window resizes
        def update_credit_position(event=None):
            if credit_text_id[0]:
                try:
                    canvas.coords(credit_text_id[0], root.winfo_width() - 10, root.winfo_height() - 15)
                except:
                    pass
        
        root.bind("<Configure>", update_credit_position, add="+")

    def close_app():
        root.destroy()
        sys.exit()

    def open_folder():
        if sys.platform == 'darwin':
            subprocess.run(['open', SCANS_DIR])
        elif sys.platform == 'win32':
            os.startfile(SCANS_DIR)
        else:
            subprocess.run(['xdg-open', SCANS_DIR])

    def delete_all_scans():
        try:
            subprocess.run(["rm", "-rf", SCANS_DIR], check=True)
            messagebox.showinfo("Deleted", "All scans deleted.")
            # Reset to start after deletion
            show_agreement_selection()
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Error", f"Failed to delete scans: {e}")

    def perform_scan():
        # This function sets up the scanning process
        
        # 1. Get initial state for change detection
        target_file = os.path.join(SCANS_DIR, INITIAL_IMAGE_NAME)
        initial_mtime = 0
        if os.path.exists(target_file):
            initial_mtime = os.path.getmtime(target_file)
            
        # 2. Define the background scan task
        def scan_task():
            try:
                if not os.path.exists(SCANS_DIR):
                    os.makedirs(SCANS_DIR)
                
                # Run the actual scan command (touch for now)
                # In a real scenario, this would block until scan is done
                subprocess.run(["touch", target_file], check=True)
                
            except Exception as e:
                # We can't easily show a messagebox from a thread, 
                # but we could set a flag or print to stderr
                print(f"Scan failed: {e}")

        # 3. Start the scan in a background thread
        threading.Thread(target=scan_task, daemon=True).start()
        
        # 4. Show the loading screen and wait
        show_scanning_window(time.time(), initial_mtime)

    def show_scanning_window(start_time, initial_mtime):
        clear_window()
        y = 20
        y = draw_logo(y)
        
        y = draw_text(y, "Scanning... Please wait", size=16)
        
        # Load and display GIF
        frames = []
        gif_item_id = None
        
        try:
            from PIL import Image, ImageTk, ImageSequence
            if os.path.exists("tri-spinner.gif"):
                im = Image.open("tri-spinner.gif")
                # Load all frames
                for frame in ImageSequence.Iterator(im):
                    frames.append(ImageTk.PhotoImage(frame.copy()))
            else:
                y = draw_text(y, "(GIF not found)", size=12)
        except Exception as e:
            print(f"Error loading GIF: {e}")
            
        if frames:
            # Display first frame
            current_images.extend(frames) # Keep ref
            gif_item_id = canvas.create_image(250, y + 20, image=frames[0], tag="ui", anchor="n")
            
        # Animation loop
        def animate(frame_index):
            try:
                # Check if we are still on the scanning screen (item exists)
                if not canvas.find_withtag(gif_item_id):
                    return
                if frames:
                    frame_index = (frame_index + 1) % len(frames)
                    canvas.itemconfig(gif_item_id, image=frames[frame_index])
                    root.after(100, lambda: animate(frame_index))
            except Exception:
                pass
        
        if frames and gif_item_id:
            animate(0)

        draw_snow_toggle()
        draw_credit_text()

        # Check for completion loop
        def check_completion():
            target_file = os.path.join(SCANS_DIR, INITIAL_IMAGE_NAME)
            is_done = False
            
            # Check if file exists and is newer
            if os.path.exists(target_file):
                current_mtime = os.path.getmtime(target_file)
                if current_mtime > initial_mtime:
                    is_done = True
            
            # Enforce minimum 1 second duration
            elapsed = time.time() - start_time
            if is_done and elapsed >= 1.0:
                show_post_scan()
            else:
                # Keep checking
                root.after(200, check_completion)
                
        # Start checking
        check_completion()

    # --- States ---

    def show_agreement_selection():
        clear_window()
        y = 20
        y = draw_logo(y)
        
        y = draw_text(y, "This is the Kzoo Makers agreement tool.\nWhich agreement do you want to sign?", size=14)
        y += 10 # Extra spacing

        def open_agreement(name):
            urls = {
                "Member Liability Agreement": "https://google.com/search?q=Member+Liability+Agreement",
                "Visitor Liability Agreement": "https://google.com/search?q=Visitor+Liability+Agreement",
                "Workshop Liability Agreement": "https://google.com/search?q=Workshop+Liability+Agreement"
            }
            webbrowser.open(urls.get(name, "https://google.com"))
            show_scan_prompt()

        y = draw_button(y, "Member Liability Agreement", lambda: open_agreement("Member Liability Agreement"))
        y = draw_button(y, "Visitor Liability Agreement", lambda: open_agreement("Visitor Liability Agreement"))
        y = draw_button(y, "Workshop Liability Agreement", lambda: open_agreement("Workshop Liability Agreement"))
        
        y += 20  # Extra spacing before quit button
        y = draw_button(y, "Quit", close_app)
        
        draw_snow_toggle()
        draw_credit_text()

    def show_scan_prompt():
        clear_window()
        y = 20
        y = draw_logo(y)
        
        # Scanner Image
        try:
            from PIL import Image, ImageTk
            if os.path.exists(SCANNER_DISPLAY_IMAGE):
                img = Image.open(SCANNER_DISPLAY_IMAGE)
                base_width = 300
                w_percent = (base_width / float(img.size[0]))
                h_size = int((float(img.size[1]) * float(w_percent)))
                img = img.resize((base_width, h_size), Image.Resampling.LANCZOS)
                
                photo = ImageTk.PhotoImage(img)
                current_images.append(photo)
                canvas.create_image(250, y + h_size//2, image=photo, tag="ui")
                y += h_size + 20
        except Exception as e:
            print(f"Could not load scanner image: {e}")

        y = draw_text(y, "Read the member agreement.\nTo scan ID card:\n1. Place ID in scanner, top left photo facing down.\n2. Close lid\n3. Click yes", size=14)
        y += 10

        # Side by side buttons
        b_yes = tk.Button(root, text="Yes", command=perform_scan, font=("Arial", 12), fg=BTN_FG, width=10)
        b_no = tk.Button(root, text="Go back", command=show_agreement_selection, font=("Arial", 12), fg=BTN_FG, width=10)
        
        try:
             b_yes.configure(highlightbackground=THEME_BG)
             b_no.configure(highlightbackground=THEME_BG)
        except: pass

        # Place roughly centered
        canvas.create_window(180, y, window=b_yes, tag="ui", anchor="n")
        canvas.create_window(320, y, window=b_no, tag="ui", anchor="n")
        
        draw_snow_toggle()
        draw_credit_text()

    def show_post_scan():
        clear_window()
        y = 20
        y = draw_logo(y)
        
        y = draw_text(y, "Image scanned, complete your agreement form by uploading the scanned image. When you click the box where the ID goes, you can navigate to the scans folder on the desktop.", size=14)
        y += 20

        y = draw_button(y, "Open folder with images", open_folder)
        y = draw_animated_button(y, "Delete all scanned images", delete_all_scans, "trashcan.gif", text_color="red", gif_size=(40, 40))
        
        draw_snow_toggle()
        draw_credit_text()


    # Start the app
    show_agreement_selection()
    root.mainloop()

if __name__ == "__main__":
    run_gui()
