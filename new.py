import tkinter as tk
from tkinter import *
from tkinter import messagebox as mess
from tkinter import ttk
from tkinter import simpledialog
from tkinter import Tk, Label, Button, Entry, PhotoImage, Canvas
from PIL import Image, ImageTk
import tkinter.simpledialog as tsd
import os
import cv2
import numpy as np
from PIL import Image
import datetime
import datetime
import time
import mysql.connector
import csv
from datetime import datetime, timedelta
from tkinter import messagebox

def connect_to_db():
    return mysql.connector.connect(
        host="localhost",
        user="attendance_user",
        password="attendance_password",
        database="attendance_db"
    )

# Clear button
def clear():
    txt.delete(0, 'end')
    txt2.delete(0, 'end')
    res = "1) Take Images  ===> 2) Save Profile"
    message1.configure(text=res)

def search_records():
    query = search_var.get().lower()
    found = False  
    
    for item in tb.get_children():
        name = tb.item(item, "values")[0].lower()
        if query in name:
            tb.item(item, tags=('match',))
            tb.tag_configure('match', foreground='red')  
            found = True  
    
    if not found:
        messagebox.showerror("Search Result", "No matching records found.")

# Check for haarcascade file
def check_haarcascadefile():
    if not os.path.isfile("haarcascade_frontalface_default.xml"):
        mess._show(title='File missing', message='Haarcascade file is missing. Please contact support.')
        window.destroy()

removed_records = [] 

def remove_record(event):
    selected_items = tb.selection()  

    if selected_items:
        for item in selected_items:
            record_id = tb.item(item, "text")
            
            if record_id not in removed_records:
                removed_records.append(record_id)

            tb.delete(item)

def populate_fine_treeview(tb, subject=None):
    tb.delete(*tb.get_children())  # Clear existing data in the Treeview
    
    # Fetch attendance data
    attendance_data = fetch_attendance_data(subject)
    
    # Define the time threshold as a timedelta for comparison (8:00 AM)
    time_threshold = timedelta(hours=8)
    
    # Fixed fine amount for late arrivals
    fixed_fine = 100
    
    for row in attendance_data:
        record_id = row[0]  # Assuming the first column is the unique record ID
        arrival_time = row[3]  # Ensure this is the correct index for the time
        
        # Skip this record if it's in the removed list
        if record_id in removed_records:
            continue
        
        if arrival_time > time_threshold:
            fine = fixed_fine
        else:
            fine = 0
        
        # Insert data into the Treeview, including the fine amount
        tb.insert('', 'end', text=record_id, values=(row[1], row[2], str(arrival_time), f"${fine}"))

def populate_treeview(subject=None):
    tb.delete(*tb.get_children())  # Clear existing data in the Treeview
    attendance_data = fetch_attendance_data(subject)
    
    for row in attendance_data:
        tb.insert('', 'end', text=row[0], values=(row[1], row[2], row[3], row[4]))

password_set_flag = False

# Function to check if password is set or not, and set the flag accordingly
def check_password_at_startup():
    """Check if the password is set at program startup and set the flag."""
    global password_set_flag
    if os.path.isfile("Pass_Train/pass.txt"):  # Check if the password file exists
        password_set_flag = True  # Password is set
    else:
        password_set_flag = False  # No password is set

# Function to be called when clicking "Save Profile" on the register window
def save_profile_from_register_window():
    """Called when the user clicks Save Profile on the register window."""
    global password_set_flag
    if not password_set_flag:
        set_new_password()  # Prompt to set a new password
    else:
        psw_for_save_profile()  # Ask for existing password

def set_new_password():
    """Prompt the user to set a new password if one isn't set."""
    new_pass = simpledialog.askstring('It looks like you have not set a Password previously', 'Please enter set a password:', show='*')
    if new_pass:
        # Write the new password to the password file
        assure_path_exists("Pass_Train/")
        with open("Pass_Train/pass.txt", "w") as tf:
            tf.write(new_pass)
        messagebox.showinfo('Password Set', 'Password has been set successfully!')
        
        global password_set_flag
        password_set_flag = True  # Password is now set
        psw_for_save_profile()  # Now prompt the user to enter the password as confirmation
    else:
        messagebox.showerror('Error', 'Password was not set!')


def psw_for_save_profile():
    """This function asks the user to enter their password if it is already set."""
    global pass_window
    pass_window = tk.Tk()
    pass_window.geometry("400x250")
    pass_window.resizable(False, False)
    pass_window.title("Enter Password")
    pass_window.configure(background="gray20")  # Set background color for the window

    # Set the padding to give the UI better spacing
    padding_x = 20
    padding_y = 20

    lbl = tk.Label(pass_window, text='Enter Password:', font=('Helvetica', 14, 'bold'), fg="white", bg="gray20")
    lbl.pack(padx=padding_x, pady=padding_y)  # Use pack with padding for better layout

    global pass_entry
    pass_entry = tk.Entry(pass_window, width=25, fg="white", bg="black", relief='solid', font=('Helvetica', 14), show='*')
    pass_entry.pack(padx=padding_x, pady=padding_y)

    save_btn = tk.Button(pass_window, text="Save Profile", command=check_password_for_save_profile, fg="grey", bg="white", font=('Helvetica', 12, 'bold'))
    save_btn.pack(padx=padding_x, pady=(padding_y, 10))

    forgot_btn = tk.Button(pass_window, text="Forgot Password?", command=forgot_password_for_save_profile, fg="grey", bg="white", font=('Helvetica', 12, 'bold'))
    forgot_btn.pack(padx=padding_x, pady=(0, padding_y))

    pass_window.mainloop()




# Function to check if the entered password matches the saved password
def check_password_for_save_profile():
    """Verify if the entered password matches the saved password."""
    entered_password = pass_entry.get()

    # Open the saved password file to check against the entered password
    with open("Pass_Train/pass.txt", "r") as tf:
        stored_password = tf.read()
    
    if entered_password == stored_password:
        messagebox.showinfo("Success", "Password correct! Proceeding to save profile...")
        pass_window.destroy()  # Close password window after successful entry
        save_profile_logic()  # Proceed to save the profile after password verification
    else:
        messagebox.showerror("Error", "Incorrect password! Please try again.")

# Forgot Password functionality - resetting via security question
def forgot_password_for_save_profile():
    """Function to reset the password via a security question."""
    
    def ask_security_question():
        """Sub-function to ask security question in the same window and prevent window collapse."""
        security_ans_input = simpledialog.askstring('Forgot Password', 'What is the name of your hometown?', parent=pass_window)

        with open("Pass_Train/security.txt", "r") as sf:
            stored_security_answer = sf.read()

        # Check if the input matches the stored answer
        if security_ans_input == stored_security_answer:
            # Correct answer - proceed to reset the password
            new_pass = simpledialog.askstring('Reset Password', 'Enter your new password:', show='*', parent=pass_window)
            if new_pass:
                with open("Pass_Train/pass.txt", "w") as tf:
                    tf.write(new_pass)
                messagebox.showinfo('Password Reset', 'Password has been reset. Please enter the new password to continue.', parent=pass_window)
                # Instead of closing the window, reset the form and allow password entry
                pass_entry.delete(0, 'end')  # Clear the existing password entry box
                pass_entry.focus()  # Refocus on the password entry box for the new password
        else:
            # Incorrect answer - stay on the same window and allow retry
            messagebox.showerror('Incorrect Answer', 'The answer to the security question is incorrect!', parent=pass_window)
            ask_security_question()  # Prompt again for the security question without closing the window

    if not os.path.isfile("Pass_Train/security.txt"):
        messagebox.showinfo('Security Setup Not Found', 'No security question set. Please set up a security question now.', parent=pass_window)
        security_ans = simpledialog.askstring('Set Security Question', 'What is the name of your hometown?', parent=pass_window)
        if security_ans:
            with open("Pass_Train/security.txt", "w") as sf:
                sf.write(security_ans)
            messagebox.showinfo('Setup Complete', 'Security question has been set.', parent=pass_window)
        else:
            messagebox.showerror('Setup Incomplete', 'Security question was not set. Please try again.', parent=pass_window)
        return
    
    # Ask the security question if already set
    ask_security_question()  # Call the security question prompt


# Ensure the directory path exists
def assure_path_exists(path):
    """Ensure the directory exists to store password and security question."""
    dir = os.path.dirname(path)
    if not os.path.exists(dir):
        os.makedirs(dir)

profile_saved = False  # Add this at the beginning of your script

def save_profile_logic():
    global profile_saved
    if profile_saved:  # Check if the profile is already saved
        return  # Do nothing if the profile is already saved

    # Continue with saving the profile
    print("Profile saving initiated...")
    if not images_taken:
        messagebox.showerror("Error", "Please take images before saving the profile.")
        return
    
    db = connect_to_db()
    cursor = db.cursor()
    
    Id = txt.get()
    name = txt2.get()

    if not Id or not name:
        messagebox.showerror("Error", "Student ID and Name fields cannot be empty!")
        return
    
    try:
        cursor.execute("INSERT INTO students (student_id, name) VALUES (%s, %s)", (Id, name))
        db.commit()
        messagebox.showinfo("Success", f"Profile for Student ID: {Id} has been saved successfully!")
        profile_saved = True  # Mark profile as saved
    except Exception as e:
        db.rollback()
        messagebox.showerror("Error", f"An error occurred while saving the profile: {str(e)}")
    db.close()


# Flag to track if images were taken
images_taken = False

# Check if password is set when the program starts
check_password_at_startup()

def validate_fields():
    student_id = txt.get()
    student_name = txt2.get()

    if not student_id or not student_name:
        messagebox.showerror("Error", "Student ID and Name fields cannot be empty!")
        return False
    
    if not student_id.isdigit():
        messagebox.showerror("Error", "Student ID must contain only numbers!")
        return False

    return True

def TakeImages():
    if not validate_fields():  
        return 
    
    assure_path_exists("TrainingImage/")
    check_haarcascadefile()
    
    db = connect_to_db()
    cursor = db.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS students (serial INT AUTO_INCREMENT PRIMARY KEY, student_id VARCHAR(255), name VARCHAR(255))")
    
    Id = txt.get()
    name = txt2.get()
    
    if name.isalpha() or ' ' in name:
        cam = cv2.VideoCapture(0)
        harcascadePath = "haarcascade_frontalface_default.xml"
        detector = cv2.CascadeClassifier(harcascadePath)
        sampleNum = 0
        
        cursor.execute("SELECT MAX(serial) FROM students")
        result = cursor.fetchone()
        serial = result[0] + 1 if result[0] else 1
        
        while True:
            ret, img = cam.read()
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = detector.detectMultiScale(gray, 1.05, 5)
            
            for (x, y, w, h) in faces:
                cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
                sampleNum += 1
                cv2.imwrite(f"TrainingImage/{name}.{serial}.{Id}.{sampleNum}.jpg", gray[y:y + h, x:x + w])
                cv2.imshow('Taking Images', img)
            
            if cv2.waitKey(100) & 0xFF == ord('q'):
                break
            elif sampleNum > 20:
                break
        
        cam.release()
        cv2.destroyAllWindows()
        
        res = f"Images Taken for ID: {Id}"
        cursor.execute("INSERT INTO students (student_id, name) VALUES (%s, %s)", (Id, name))
        db.commit()
        
        # Update UI message
        message1.configure(text=res)
        
        # Enable the "Save Profile" button after images are successfully taken
        global images_taken
        images_taken = True
        trainImg.config(state=tk.NORMAL)  # Enable Save Profile button
        
    else:
        messagebox.showerror("Error", "Enter a valid name (only alphabetic characters allowed).")
    
    db.close()

def TrainImages():
    check_haarcascadefile()
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    harcascadePath = "haarcascade_frontalface_default.xml"
    detector = cv2.CascadeClassifier(harcascadePath)
    faces, IDs = getImagesAndLabels("TrainingImage")
    
    if len(faces) == 0:
        mess._show(title='No Registrations', message='Please register someone first!')
        return
    
    try:
        recognizer.train(faces, np.array(IDs))
        recognizer.save("Pass_Train/Trainner.yml")
        res = "Profile Saved Successfully"
        message1.configure(text=res)
        go_to_main_menu()  # Redirect to the main menu after saving the profile
    except Exception as e:
        mess._show(title='Error', message=str(e))

def getImagesAndLabels(path):
    imagePaths = [os.path.join(path, f) for f in os.listdir(path)]
    faces = []
    Ids = []
    for imagePath in imagePaths:
        pilImage = Image.open(imagePath).convert('L')
        imageNp = np.array(pilImage, 'uint8')
        ID = int(os.path.split(imagePath)[-1].split(".")[1])
        faces.append(imageNp)
        Ids.append(ID)
    return faces, Ids

def fetch_attendance_data(subject=None):
    db = connect_to_db()
    cursor = db.cursor()
    if subject:
        cursor.execute("SELECT * FROM attendance WHERE subject=%s", (subject,))
    else:
        cursor.execute("SELECT * FROM attendance")
    rows = cursor.fetchall()
    db.close()
    return rows
    
def TrackImages():
    check_haarcascadefile()
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read("Pass_Train/Trainner.yml")
    harcascadePath = "haarcascade_frontalface_default.xml"
    faceCascade = cv2.CascadeClassifier(harcascadePath)
    
    db = connect_to_db()
    cursor = db.cursor()
    
    cursor.execute("CREATE TABLE IF NOT EXISTS attendance (student_id VARCHAR(255), name VARCHAR(255), date DATE, time TIME, subject VARCHAR(255))")
    
    cam = cv2.VideoCapture(0)
    font = cv2.FONT_HERSHEY_SIMPLEX
    
    inserted_ids = set()  # flag to track inserted attendance
    
    while True:
        ret, im = cam.read()
        if not ret or im is None:
            print("Failed to grab frame")
            continue

        gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        faces = faceCascade.detectMultiScale(gray, 1.2, 5)
        
        for (x, y, w, h) in faces:
            cv2.rectangle(im, (x, y), (x + w, y + h), (255, 0, 0), 2)
            Id, conf = recognizer.predict(gray[y:y + h, x:x + w])
            
            print(f"Recognized Id: {Id}, Confidence: {conf}")
            
            if conf < 80:
                cursor.execute("SELECT name FROM students WHERE serial=%s", (str(Id),))
                result = cursor.fetchone()
                if result:
                    name = result[0]
                    print(f"Name found: {name}")
                else:
                    print(f"No name found for student_id {Id}")
                    name = 'Unknown'
            else:
                name = 'Unknown'
            
            cv2.putText(im, str(name), (x, y + h), font, 1, (255, 255, 255), 2)
            
            if name != 'Unknown' and Id not in inserted_ids:
                ts = time.time()
                date = datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
                timeStamp = datetime.fromtimestamp(ts).strftime('%H:%M:%S')
                
                # Prompt user to enter subject name
                subject = tsd.askstring("Subject", "Enter Subject Name:")
                if subject:
                    cursor.execute("INSERT INTO attendance (student_id, name, date, time, subject) VALUES (%s, %s, %s, %s, %s)",
                                (str(Id), name, date, timeStamp, subject))
                    db.commit()
                    print(f"Inserted attendance for {name} ({Id}) for subject {subject}")
                    inserted_ids.add(Id)  # mark attendance as inserted
                    
                    # Display the recognized frame for 5 seconds before closing
                    cv2.imshow('Tracking', im)
                    cv2.waitKey(5000)  # 5000 ms = 5 seconds
                    
                    # Break out of both loops
                    cam.release()
                    cv2.destroyAllWindows()
                    db.close()
                    populate_treeview()
                    return
        
        cv2.imshow('Tracking', im)
        
        if cv2.waitKey(1) == ord('q'):
            break
    
    cam.release()
    cv2.destroyAllWindows()
    db.close()

def save_attendance_to_csv():
    with open('attendance_data.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["Name", "Date", "Time", "Serial No"])
        
        for row_id in tb.get_children():
            row = tb.item(row_id)['values']
            writer.writerow(row)
    
    mess.showinfo("Success", "Attendance data saved to attendance_data.csv")


# UI components =====================================================

def initial_menu():
    global menu_window
    menu_window = Tk()
    menu_window.title("Initial Menu")
    menu_window.attributes('-fullscreen', True)  

    image = Image.open("bac.jpeg")

    screen_width = menu_window.winfo_screenwidth()
    screen_height = menu_window.winfo_screenheight()
    image = image.resize((screen_width, screen_height), Image.LANCZOS)
    bg_image = ImageTk.PhotoImage(image)

    canvas = Canvas(menu_window, width=screen_width, height=screen_height)
    canvas.pack(expand=True, fill='both')

    canvas.create_image(0, 0, image=bg_image, anchor="nw")

    title = Label(menu_window, text="Face Recognition Based Attendance and Fine System", bg="white", fg="black", font=('times', 20, 'bold'))
    canvas.create_window(screen_width // 2, 50, window=title, width=1280, height=50)

    take_attendance_button = Button(menu_window, text="Take and See Attendance", command=lambda: open_main_window(menu_window, "attendance"), fg="black", bg="lightblue", height=2, width=30, font=('times', 12, 'bold'))
    canvas.create_window(screen_width // 2, 450, window=take_attendance_button, width=220, height=50)

    register_student_button = Button(menu_window, text="Register a Student", command=lambda: open_main_window(menu_window, "register"), fg="black", bg="lightblue", height=2, width=30, font=('times', 12, 'bold'))
    canvas.create_window(screen_width // 3, 450, window=register_student_button, width=220, height=50)

    fine_button = Button(menu_window, text="Fine Management", command=lambda: open_main_window(menu_window, "fine"), fg="black", bg="lightblue", height=2, width=30, font=('times', 12, 'bold'))
    canvas.create_window(screen_width // 1.5, 450, window=fine_button, width=220, height=50)

    menu_window.mainloop()

def open_main_window(window, option):
    global tb, message, message1, message2, txt, txt2, trainImg

    # Clear the existing content
    for widget in window.winfo_children():
        widget.destroy()

    window.configure(background='white')

    if option == "attendance":
        window.resizable(False, False)
        window.title("Take Attendance")

        # Load pic2.jpeg using PIL
        image2 = Image.open("pic2.jpeg")
        image2 = image2.resize((window.winfo_screenwidth(), window.winfo_screenheight()), Image.LANCZOS)
        bg_image2 = ImageTk.PhotoImage(image2)

        # Add pic2.jpeg as a background image label
        bg_label = tk.Label(window, image=bg_image2)
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)


        # Treeview setup
        tb = tk.ttk.Treeview(window, columns=("name", "date", "time", "serial"), show='headings', height=15)
        tb.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        tb.heading("name", text="Name")
        tb.heading("date", text="Date")
        tb.heading("time", text="Time")
        tb.heading("serial", text="Serial No")

        # Populate treeview with attendance data
        populate_treeview()

        # Track images button
        track_img_btn = tk.Button(window, text="Take Attendance", command=TrackImages, fg="black", bg="white", height=2, width=30, font=('times', 12, 'bold'))
        track_img_btn.place(relx=0.35, y=180, anchor=tk.CENTER)

        # Save button
        save_btn = tk.Button(window, text="Save to CSV", command=save_attendance_to_csv, fg="black", bg="white", height=2, width=30, font=('times', 12, 'bold'))
        save_btn.place(relx=0.65, y=180, anchor=tk.CENTER)

        back_to_initial_menu_btn = tk.Button(window, text="Back to Initial Menu", command=lambda: back_to_initial_menu(window), fg="black", bg="lightblue", height=2, width=30, font=('times', 12, 'bold'))
        back_to_initial_menu_btn.place(relx=0.5, y=700, anchor=tk.CENTER)

        # Keep a reference to the image to avoid garbage collection
        window.bg_image2 = bg_image2
       
    
    elif option == "fine":
        window.title("Fine Management")
        window.resizable(False, False)

    # Global declaration for search_var so it's accessible in the search_records function
        global search_var
        search_var = tk.StringVar()

        window.resizable(False, False)
        window.title("Fine Management")

        # Load pic3.jpg using PIL
        image3 = Image.open("pic3.jpg")
        image3 = image3.resize((window.winfo_screenwidth(), window.winfo_screenheight()), Image.LANCZOS)
        bg_image3 = ImageTk.PhotoImage(image3)

        # Add pic3.jpg as a background image label
        bg_label = tk.Label(window, image=bg_image3)
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)


        # Search functionality for fines
        search_var = tk.StringVar()
        search_entry = tk.Entry(window, textvariable=search_var, font=('times', 12))
        search_entry.place(relx=0.58, y=250, anchor=tk.CENTER)

        search_btn = tk.Button(window, text="Search", command=search_records, fg="black", bg="white", height=1, width=10, font=('times', 12, 'bold'))
        search_btn.place(relx=0.65, y=250, anchor=tk.CENTER)

        # Treeview setup for displaying fines
        tb = ttk.Treeview(window, columns=("name", "date", "time", "fine", "action"), show='headings', height=15)
        tb.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        tb.heading("name", text="Name")
        tb.heading("date", text="Date")
        tb.heading("time", text="Time")
        tb.heading("fine", text="Fine")
        tb.heading("action", text="Action")

        # Populate Treeview with fine management data
        populate_fine_treeview(tb)

        # Add the action column to remove fines
        for item in tb.get_children():
            tb.set(item, "action", "Remove Fine")  # Insert "Remove Fine" text into the Action column
            tb.tag_configure('remove', foreground='green')  # Set the initial color to green
            tb.item(item, tags=('remove',))  # Ensure the remove tag is always present

        # Bind left-click on the Treeview to the remove_record function
        tb.bind('<Button-1>', remove_record)

        # Save to CSV button
        save_btn = tk.Button(window, text="Save to CSV", command=save_attendance_to_csv, fg="black", bg="white", height=2, width=30, font=('times', 12, 'bold'))
        save_btn.place(relx=0.5, y=670, anchor=tk.CENTER)

        # Back button to return to the initial menu
        back_to_initial_menu_btn = tk.Button(window, text="Back to Initial Menu", command=lambda: back_to_initial_menu(window), fg="black", bg="lightblue", height=2, width=30, font=('times', 12, 'bold'))
        back_to_initial_menu_btn.place(relx=0.5, y=750, anchor=tk.CENTER)

        # Keep a reference to the image to avoid garbage collection
        window.bg_image3 = bg_image3
        
        
    elif option == "register":
        window.resizable(False, False)
        window.title("Add a Student")

        # Load the image using PIL
        image = Image.open("pic1.jpg")  # Assuming your image is named "pic1.jpg"
        image = image.resize((window.winfo_screenwidth(), window.winfo_screenheight()), Image.LANCZOS)  # Resize to window size
        bg_image = ImageTk.PhotoImage(image)

        # Create a frame to contain all widgets
        frame = tk.Frame(window, bg="white")
        frame.place(x=0, y=0, relwidth=1, relheight=1)

        # Add background image label inside the frame
        bg_label = tk.Label(frame, image=bg_image)
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Place the widgets using place() method within the frame
        lbl0 = tk.Label(frame, text="Add a registration", width=20, height=2, fg="black", bg="white", font=('times', 15, 'bold'))
        lbl0.place(relx=0.5, y=50, anchor=tk.CENTER)

        lbl = tk.Label(frame, text="Enter Student ID", width=20, height=2, fg="black", bg="white", font=('times', 15, 'bold'))
        lbl.place(relx=0.3, y=150, anchor=tk.CENTER)

        # Create the Entry widget normally and customize the border, highlight color
        txt = tk.Entry(frame, width=20, bg="white", fg="black", font=('times', 15, 'bold'),
                       highlightthickness=2, highlightbackground="black", bd=2, insertbackground="black")
        txt.place(relx=0.6, y=160, anchor=tk.CENTER)

        lbl2 = tk.Label(frame, text="Enter Name", width=20, fg="black", bg="white", height=2, font=('times', 15, 'bold'))
        lbl2.place(relx=0.3, y=250, anchor=tk.CENTER)

        # Create the Entry widget for Name with the same customizations
        txt2 = tk.Entry(frame, width=20, bg="white", fg="black", font=('times', 15, 'bold'),
                        highlightthickness=2, highlightbackground="black", bd=2, insertbackground="black")
        txt2.place(relx=0.6, y=260, anchor=tk.CENTER)

        message1 = tk.Label(frame, text="1) Take Images  ===>  2) Save Profile", bg="white", fg="black", width=30, height=1, font=('times', 15, 'bold'))
        message1.place(relx=0.5, y=350, anchor=tk.CENTER)

        clearButton = tk.Button(frame, text="Clear", command=clear, fg="black", bg="white", width=20, height=2, activebackground="white", font=('times', 15, 'bold'))
        clearButton.place(relx=0.3, y=450, anchor=tk.CENTER)

        # "Take Images" button
        takeImg = tk.Button(window, text="Take Images", command=TakeImages, fg="black", bg="white", width=20, height=3, activebackground="white", font=('times', 15, 'bold'))
        takeImg.place(relx=0.7, y=450, anchor=tk.CENTER)

        # "Save Profile" button (initially disabled)
        trainImg = tk.Button(window, text="Save Profile", command=save_profile_from_register_window, fg="black", bg="white", width=20, height=3, activebackground="white", font=('times', 15, 'bold'), state=tk.DISABLED)
        trainImg.place(relx=0.5, y=550, anchor=tk.CENTER)

        message = tk.Label(frame, text="", bg="white", fg="black", width=30, height=2, activebackground="white", font=('times', 15, 'bold'))
        message.place(relx=0.3, y=630, anchor=tk.CENTER)

        message2 = tk.Label(frame, text="", bg="white", fg="black", width=30, height=2, activebackground="white", font=('times', 15, 'bold'))
        message2.place(relx=0.7, y=630, anchor=tk.CENTER)

        back_to_initial_menu_btn = tk.Button(frame, text="Back to Initial Menu", command=lambda: back_to_initial_menu(window), fg="black", bg="lightblue", height=2, width=30, font=('times', 12, 'bold'))
        back_to_initial_menu_btn.place(relx=0.5, y=700, anchor=tk.CENTER)

        # Keep a reference to the image to avoid garbage collection
        window.bg_image = bg_image

        def fetch_total_registrations():
            db = connect_to_db()
            cursor = db.cursor()

            try:
                cursor.execute("SELECT COUNT(*) FROM students")
                total_registrations = cursor.fetchone()[0]
                return total_registrations
            except mysql.connector.Error as err:
                print(f"Error fetching total registrations: {err}")
                return 0
            finally:
                cursor.close()
                db.close()

        message.configure(text='Total Registrations : '+str(fetch_total_registrations()))

def back_to_initial_menu(window):
    window.destroy()
    initial_menu()

initial_menu()
