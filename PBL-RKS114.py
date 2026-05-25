
from tkinter import *
from tkinter import messagebox, filedialog
from PIL import ImageTk, Image
from mysql.connector import errors
import bcrypt
import mysql.connector
import os

#font
font1 = ('montserrat', 23, 'bold')
font2 = ('montserrat', 11)
font3 = ('montserrat', 9)

#MYSQL

#fungsi mengkonek ke mysql
def initialize_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root"
        )
        cursor = conn.cursor()
        create_database(cursor)
        create_table(cursor)
        return conn, cursor
    except mysql.connector.Error as e:
        print(f"Error during database connection: {e}")
        messagebox.showerror("Database Connection Error", "Unable to connect to the database.")
        raise

#fungsi membuat database
def create_database(cursor):
    try:
        cursor.execute("SHOW DATABASES")
        temp = cursor.fetchall()
        databases = [item[0] for item in temp]

        if "pbl_rks_114" not in databases:
            cursor.execute("CREATE DATABASE pbl_rks_114")

        cursor.execute("USE pbl_rks_114")
    except mysql.connector.Error as e:
        print(f"Error creating database: {e}")
        raise

#fungsi membat tabel
def create_table(cursor):
    cursor.execute("SHOW TABLES")
    temp = cursor.fetchall()
    tables = [item[0] for item in temp]

    if "users" not in tables:
        cursor.execute("""CREATE TABLE users(
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(21) UNIQUE,
            password VARCHAR(60),
            fullName VARCHAR(50)
        )""")

#fungsi memanggil database akun kita yg disimpan untuk login
def login(cursor, data):
    cursor.execute("SELECT username, password, fullname FROM users WHERE username = %s", (data["username"],))
    result = cursor.fetchone()

    if result and bcrypt.checkpw(data["password"].encode('utf-8'), result[1].encode('utf-8')):
        return result
    else:
        return None

#fungsi di register apabila kita sudah seleai buat akun 
def register(cursor, conn, data):
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(data["password"].encode('utf-8'), salt)

    cursor.execute("INSERT INTO users (username, password, fullName) VALUES (%s, %s, %s)",
                   (data["username"], hashed_password, data["fullName"]))

    conn.commit()
    messagebox.showinfo("Registration Successful", "Account has been successfully registered!")

#GUI

#halaman login
class LoginPage:
    #fungsi buat halaman
    def __init__(self, master):
        self.master = master
        self.master.title('PBL-RKS114')
        self.master.geometry('1280x660+0+0')
        iconweb = PhotoImage(file= 'C:/Users/hamma/OneDrive/Pictures/Wallpaper/Logo_Politeknik_Negeri_Batam.png')
        self.master.iconphoto(False,iconweb)
        self.master.bg_image = PhotoImage(file='C:/Users/hamma/OneDrive/Pictures/Wallpaper/gambar5.png')
        bg_label = Label(self.master, image=self.master.bg_image)
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        self.master.resizable(False, False)
        self.create_widgets()

    #fungsi frame login
    def create_widgets(self):

        #untuk bingkai login
        self.frame = Frame(self.master, width=425, height=460, bg="#F7F6F2")
        self.frame.place(x=870, y=50)

        #untuk teks signin
        self.heading = Label(self.frame, text='Sign In', fg='#4B6586', bg='#F7F6F2', font=font1)
        self.heading.place(x=135, y=50)

        #untuk ngisi usernamenya
        self.username_entry = Entry(self.frame, width=21, fg='black', border=0, bg="#F7F6F2", font=font2)
        self.username_entry.place(x=115, y=150)
        self.username_entry.insert(0, 'Username')
        self.username_entry.bind('<FocusIn>', self.on_enter)
        self.username_entry.bind('<FocusOut>', self.on_leave)

        #cuma garis pembatas antara username dengan passwoed
        Frame(self.frame, width=180, height=2, bg='#4B6586').place(x=115, y=175)

        #untuk ngisi passwordnya
        self.password_entry = Entry(self.frame, width=21, fg='black', border=0, bg="#F7F6F2", font=font2)
        self.password_entry.place(x=115, y=205)
        self.password_entry.insert(0, 'Password')
        self.password_entry.bind('<FocusIn>', self.on_enter)
        self.password_entry.bind('<FocusOut>', self.on_leave)

        #cuma garis pembatas dibawah password
        Frame(self.frame, width=180, height=2, bg='#4B6586').place(x=115, y=230)

        #tombol sig in
        Button(self.frame, width=14, pady=7, text='Sign In', bg='#4B6586', fg='white', cursor='hand2', border=0, command=self.signin).place(x=150, y=290)

        # untuk tulisan dont have an account
        label = Label(self.frame, text="Don't have an account?", fg='black', bg='#F7F6F2')
        label.place(x=115, y=340)

        #tulisan sign up yang sebenarnya itu tombol yang transparan 
        sign_up = Button(self.frame, width=6, text='Sign Up', border=0, bg='#F7F6F2', cursor='hand2', fg='#4B6586', command=self.open_register_page)
        sign_up.place(x=242, y=340)

    #fungsi username dan password ketika di enter
    def on_enter(self, event):
        if event.widget.get() in ['Username', 'Password']:
            event.widget.delete(0, 'end')
            event.widget.config(fg='black', show='*' if event.widget == self.password_entry else '')

    #fungsi username dan password ketika ga dipakai akan berwarna abu abu gitu ( bila blm diisi apa apa ya)
    def on_leave(self, event):
        if not event.widget.get():
            event.widget.insert(0, 'Username' if event.widget == self.username_entry else 'Password')
            event.widget.config(fg='grey', show='' if event.widget == self.password_entry else '')

    #nahh fungsi yang dijalankan apabila kita menekan tombol sign in tadi
    def signin(self):
        data = {}
        data["username"] = self.username_entry.get()
        data["password"] = self.password_entry.get()
        
        entered_username = self.username_entry.get()
        entered_password = self.password_entry.get()
    # ini jika apabila kita tidak isi apa dan langsung tekan tombol singin , maka akan muncul POP UP Login Failed
        if entered_username == 'Username' or entered_password == 'Password':
            messagebox.showerror("Login Failed", "Please fill a valid username and password.")
            return

        data = {"username": entered_username, "password": entered_password}
        result = login(cursor, data)
    #ini jika hasil tidak sesuai dengan di database maka ada POP UP login failed
        if result:
            for widget in self.frame.winfo_children():
                widget.destroy()
            self.frame.destroy()
            HomePage(self.master, username=entered_username)
        else:
            messagebox.showerror("Login Failed", "Invalid username or password. Please try again.")

            self.open_login_page()

    #ini fungsi yang mengarahkan kita ke halaman login 
    def open_login_page(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        self.frame.destroy()
        LoginPage(self.master)

    #ini fungsi yang mengarahkan kita ke halaman register apapila kita menekan tulisan 'Sign Up'
    def open_register_page(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        self.frame.destroy()
        RegisterPage(self.master)
            
# halaman register
class RegisterPage:
    #buat halamannya
    def __init__(self, master):
        self.master = master
        self.master.title('PBL-RKS114')
        self.master.geometry('1280x660+0+0')
        iconweb = PhotoImage(file= 'C:/Users/hamma/OneDrive/Pictures/Wallpaper/Logo_Politeknik_Negeri_Batam.png')
        self.master.iconphoto(False,iconweb)
        self.master.resizable(False, False)
        self.create_widgets()

    #buat frame register
    def create_widgets(self):

        #buat frame/bingkainya
        self.frame = Frame(self.master, width=400, height=400, bg="#F7F6F2")
        self.frame.place(x=427, y=70)

        #buat tulisan sign up
        self.heading = Label(self.frame, text='Sign Up', fg='#4B6586', bg='#F7F6F2', font=font1)
        self.heading.place(x=135, y=50)

        # ini entry/ buat pengisian username
        self.username_entry = Entry(self.frame, width=21, fg='black', border=0, bg="#F7F6F2", font=font2)
        self.username_entry.place(x=115, y=150)
        self.username_entry.insert(0, 'Create Username')
        self.username_entry.bind('<FocusIn>', self.on_enter)
        self.username_entry.bind('<FocusOut>', self.on_leave)

        #cuma garis pembatas antara username dengan password
        Frame(self.frame, width=180, height=2, bg='#4B6586').place(x=115, y=175)

        #pengisian password
        self.password_entry = Entry(self.frame, width=21, fg='black', border=0, bg="#F7F6F2", font=font2)
        self.password_entry.place(x=115, y=205)
        self.password_entry.insert(0, 'Create Password')
        self.password_entry.bind('<FocusIn>', self.on_enter)
        self.password_entry.bind('<FocusOut>', self.on_leave)

        #cuma garis pembatas antara password dengan fullname
        Frame(self.frame, width=180, height=2, bg='#4B6586').place(x=115, y=230)

        #pengisian fullname
        self.fullname_entry = Entry(self.frame, width=21, fg='black', border=0, bg="#F7F6F2", font=font2)
        self.fullname_entry.place(x=115, y=260)
        self.fullname_entry.insert(0, 'Enter Full Name')
        self.fullname_entry.bind('<FocusIn>', self.on_enter)
        self.fullname_entry.bind('<FocusOut>', self.on_leave)

        #pembatas username
        Frame(self.frame, width=180, height=2, bg='#4B6586').place(x=115, y=285)

        #tombol signup
        Button(self.frame, width=14, pady=7, text='Sign Up', bg='#4B6586', fg='#F7F6F2', cursor='hand2', border=0, command=self.register).place(x=150, y=315)

        #tulisan "Already have an account?"
        label = Label(self.frame, text="Already have an account?", fg='black', bg='#F7F6F2')
        label.place(x=113, y=365)

        #tombol sign in
        sign_in = Button(self.frame, width=6, text='Sign In', border=0, bg='#F7F6F2', cursor='hand2', fg='#4B6586', command=self.open_login_page)
        sign_in.place(x=251, y=365)

        self.username_entry.default_text = 'Create Username'
        self.password_entry.default_text = 'Create Password'
        self.fullname_entry.default_text = 'Enter Full Name'

    def on_enter(self, event):
        if event.widget.get() in ['Create Username', 'Create Password', 'Enter Full Name']:
            event.widget.delete(0, 'end')
            event.widget.config(fg='black', show='*' if event.widget == self.password_entry else '')

    def on_leave(self, event):
        if not event.widget.get():
            default_text = 'Create Username' if event.widget == self.username_entry else 'Create Password' if event.widget == self.password_entry else 'Enter Full Name'
            event.widget.insert(0, default_text)
            event.widget.config(fg='grey', show='' if event.widget == self.password_entry else '')
    
    def open_login_page(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        self.frame.destroy()
        LoginPage(self.master)
    
    def open_register_page(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        self.frame.destroy()
        RegisterPage(self.master)    

    def register(self):
        data = {}
        data["username"] = self.username_entry.get()
        data["password"] = self.password_entry.get()
        data["fullName"] = self.fullname_entry.get()

        default_username = self.username_entry.default_text
        default_password = self.password_entry.default_text
        default_fullname = self.fullname_entry.default_text

        entered_username = self.username_entry.get()
        entered_password = self.password_entry.get()
        entered_fullname = self.fullname_entry.get()

        if not all([entered_username, entered_password, entered_fullname]) or \
           entered_username == default_username or entered_password == default_password or entered_fullname == default_fullname:
            messagebox.showerror("Registration Failed", "Please fill in all fields.")
            return

        try:
            data = {"username": entered_username, "password": entered_password, "fullName": entered_fullname}
            register(cursor, conn, data)

            messagebox.showinfo("Registration Successful", "Account has been successfully registered!")

            self.open_login_page()

        except errors.IntegrityError as e:
            if e.errno == 1062:  # MySQL error code for duplicate entry
                messagebox.showerror("Registration Failed", "Username already exists. Please choose another username.")

                self.open_register_page()

            else:
                messagebox.showerror("Registration Failed", f"An error occurred during registration: {e}")
        except Exception as e:
            messagebox.showerror("Registration Failed", f"An unexpected error occurred: {e}")
    
class HomePage:
    def __init__(self, master, username):
        self.master = master
        self.master.title('PBL-RKS114')
        self.master.geometry('1280x660+0+0')

        iconweb = PhotoImage(file= 'C:/Users/hamma/OneDrive/Pictures/Wallpaper/Logo_Politeknik_Negeri_Batam.png')
        self.master.iconphoto(False,iconweb)
        self.master.resizable(False, False)

        self.master.bg_image = PhotoImage(file='C:/Users/hamma/OneDrive/Pictures/Wallpaper/gambar5.png')
        bg_label = Label(self.master, image=self.master.bg_image)
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        self.username = username  # Store the username as an instance variable

        full_name = self.get_full_name()

        self.create_widgets(full_name)

    def create_widgets(self, full_name):
        self.frame = Frame(self.master, width=425, height=350, bg="#F7F6F2")
        self.frame.place(x=427, y=100)

        self.heading = Label(self.frame, text='Welcome To PBL-RKS114', fg='#4B6586', bg='#F7F6F2', font=font1)
        self.heading.place(x=0, y=30)
        
        self.heading = Label(self.frame, text=f'Hallo, {full_name}!', fg='#4B6586', bg='#F7F6F2', font=font2)
        self.heading.place(x=150, y=110)
        self.heading = Label(self.frame, text='Choose your options:', fg='#4B6586', bg='#F7F6F2', font=font2)
        self.heading.place(x=130, y=150)

        Button(self.frame, width=14, pady=7, text='Tools', bg='#4B6586', fg='white', cursor='hand2', border=0, command=self.open_tools_page).place(x=155, y=200)
        
        Button(self.frame, width=14, pady=7, text='Log Out', bg='#4B6586', fg='white', cursor='hand2', border=0, command=self.logout).place(x=155, y=250)

    
    def open_tools_page(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        self.frame.destroy()
        encryptdekrip_photovideo(self.master, username=self.username)

    def logout(self):
        confirm = messagebox.askyesno("Logout Confirmation", "Are you sure you want to log out?")
        
        if confirm:
            messagebox.showinfo("Logout", "You have been successfully logged out.")
            for widget in self.frame.winfo_children():
                widget.destroy()
            self.frame.destroy()
            LoginPage(self.master)

    def get_full_name(self):
        cursor.execute(f"SELECT fullName FROM users WHERE username = '{self.username}'")
        result = cursor.fetchone()
        return result[0] if result else "User"

    def open_coming_soon(self):
        messagebox.showinfo("Coming Soon", "This menu options will arrive soon!")


class encryptdekrip_photovideo:
    def __init__(self, master, username):
        self.master = master
        self.master.geometry('1280x660+0+0')
        self.master.title("PBL-RKS114")
        self.username = username
        self.photo = None
        self.path = None

        self.create_widgets()

    def create_widgets(self):

    # bagian Text Encryption/Decryption
        #framenya 
        self.frame_text = Frame(self.master, width=330, height=300,bg='#F7F6F2')
        self.frame_text.place(x=503, y=0)

        #buat teks 'Text Encryption/Decryption'
        label_text = Label(self.frame_text, text='Text Encryption/Decryption', bg='#F7F6F2',fg='#4B6586', font=('montserrat', 12, 'bold'))
        label_text.grid(row=0, column=0, columnspan=2, pady=5)

        #buat teks 'Teks'
        label_entry_text = Label(self.frame_text, text='Text:', bg='#F7F6F2', fg='#4B6586', font=font3)
        label_entry_text.grid(row=1, column=0, columnspan=1,pady=5)

        #untuk isian teks
        self.entry_text = Entry(self.frame_text, width=30, bg='#F7F6F2')
        self.entry_text.grid(row=1, column=1, columnspan=1,pady=5)

        #buat teks 'shift'
        label_shift = Label(self.frame_text, text='Shift:', bg='#F7F6F2',fg='#4B6586',font=font3)
        label_shift.grid(row=2, column=0, columnspan=1,pady=5)

        #untuk isian penggeseran
        self.entry_shift = Entry(self.frame_text, width=30, bg='#F7F6F2')
        self.entry_shift.grid(row=2, column=1, columnspan=1,pady=5)

        #hasil
        self.result_var = StringVar()

        label_result = Label(self.frame_text, text='result:', bg='#F7F6F2', fg='#4B6586', font=font3)
        label_result.grid(row=3, column=0, columnspan=1, pady=5)

        self.entry_result = Entry(self.frame_text, textvariable=self.result_var, width=30, bg='#F7F6F2')
        self.entry_result.grid(row=3, column=1, columnspan=1, pady=5)

        #tombol enkrip
        btn_encrypt_text = Button(self.frame_text, text='Encrypt Text', command=self.on_encrypt_text, bg='#4B6586', fg='#F7F6F2', font=('montserrat', 10, 'bold'))
        btn_encrypt_text.grid(row=4, column=0,columnspan=2,  pady=5)

        #tombol dekrip
        btn_decrypt_text = Button(self.frame_text, text='Decrypt Text', command=self.on_decrypt_text, bg='#4B6586', fg='#F7F6F2', font=('montserrat', 10, 'bold'))
        btn_decrypt_text.grid(row=5, column=0,columnspan=2,  pady=5)


    # bagian Image Encryption/Decryption Section
        #frame image enkrip dekrip 
        self.frame_image = Frame(self.master, width=330, height=330, bg='#F7F6F2')
        self.frame_image.place(x=500, y=230)

        #tulisan 'Image Encryption/Decryption' 
        label_image = Label(self.frame_image, text='Image Encryption/Decryption', bg='#F7F6F2',fg='#4B6586', font=('montserrat', 12, 'bold'))
        label_image.grid(row=0, column=0, columnspan=2, pady=5)

        btn_buka = Button(self.frame_image, text='Open File', command=self.buka, bg='#4B6586', fg='#F7F6F2', font=('montserrat', 10, 'bold'))
        btn_buka.grid(row=1, column=0, pady=5)

        self.lbl = Label(self.frame_image)
        self.lbl.grid(row=1, column=1, pady=5)

        #tulisan shift
        label_shift_image = Label(self.frame_image, text='Shift:', bg='#F7F6F2',fg='#4B6586',font=font3)
        label_shift_image.grid(row=2, column=0, columnspan=1,pady=5)

        #pengisian penggeseran img
        self.entry1 = Text(self.frame_image, height=1, width=20, bg='#F7F6F2')
        self.entry1.grid(row=2, column=1, columnspan=1, pady=5)

        #button
        btn_encrypt_image = Button(self.frame_image, text='Encrypt Image', command=self.on_encrypt_image, bg='#4B6586', fg='#F7F6F2', font=('montserrat', 10, 'bold'))
        btn_encrypt_image.grid(row=3, column=0,columnspan=2, pady=5)

        btn_decrypt_image = Button(self.frame_image, text='Decrypt Image', command=self.on_decrypt_image, bg='#4B6586', fg='#F7F6F2', font=('montserrat', 10, 'bold'))
        btn_decrypt_image.grid(row=4, column=0,columnspan=2, pady=5)

        #tombol kembali ke halaman tools
        btn_back_to_tools = Button(self.frame_image, text='Back', command=self.back_to_tools, bg='#4B6586', fg='#F7F6F2', font=('montserrat', 10, 'bold'))
        btn_back_to_tools.grid(row=5, columnspan=2, pady=5)
        

#ENKRIP DEKRIP TEKS
    def encrypt(self, text, shift):
        result = ""
        for char in text:
            if char.isalpha():
                if char.isupper():
                    result += chr((ord(char) + shift - 65) % 26 + 65)
                else:
                    result += chr((ord(char) + shift - 97) % 26 + 97)
            elif char.isdigit(): 
                result += str((int(char) + shift) % 10) 
            else:
                result += char
        return result

    def decrypt(self, text, shift):
        result = ""
        for char in text:
            if char.isalpha():
                if char.isupper():
                    result += chr((ord(char) - shift - 65) % 26 + 65)
                else:
                    result += chr((ord(char) - shift - 97) % 26 + 97)
            elif char.isdigit():
                decrypted_digit = (int(char) - shift) % 10
                result += str(decrypted_digit)
            else:
                result += char
        return result

    def on_encrypt_text(self):
        plaintext = self.entry_text.get()
        shift_str = self.entry_shift.get()
        if not shift_str.isdigit():
            messagebox.showinfo("INFO", "If you want to shift, you must use numbers only.")
        else:
            shift = int(shift_str)
            ciphertext = self.encrypt(plaintext, shift)
            self.result_var.set(f"{ciphertext}")
            messagebox.showinfo("INFO", "Your message has been encrypted.")

    def on_decrypt_text(self):
        ciphertext = self.entry_text.get()
        shift_str = self.entry_shift.get()
        if not shift_str.isdigit():
            messagebox.showinfo("INFO", "If you want to shift, you must use numbers only.")
        else:
            shift = int(shift_str)
            ciphertext = self.decrypt(ciphertext, shift)
            self.result_var.set(f"{ciphertext}")
            messagebox.showinfo("INFO", "Your message has been decrypted.")


#ENKRIP DEKRIP IMAGE
    def buka(self):
        self.path = filedialog.askopenfilename(filetypes=[('jpg file', '*.jpg'), ('png file', '*.png'), ('jpeg file', '*.jpeg'),('mp4 file','.mp4')])
        if self.path:
            try:
                img = Image.open(self.path)  # Corrected the method name to Image.open
                img = img.resize((100, 100), Image.ADAPTIVE)
                self.photo = ImageTk.PhotoImage(img)
                self.lbl.config(image=self.photo)
                self.lbl.image = self.photo
            except Exception as e:
                self.photo = None
                self.lbl.config(image=self.photo)
                self.lbl.image = self.photo
                messagebox.showinfo("INFO", "Your file has been uploaded, but you can't see it.")
                self.lbl.config(text="Your file has been uploaded, but you can't see it.")

    def on_encrypt_image(self):
        if not self.path:
            messagebox.showerror("Error", "No file selected.")
            return

        key = self.entry1.get(1.0, END).strip()  # Get the key from the entry widget
        try:
            key = int(key)  # Convert the key to an integer
        except ValueError:
            messagebox.showerror("Error", "Invalid key. Please enter an integer.")
            return

        with open(self.path, 'rb') as file:
            data = bytearray(file.read())

        # XOR encryption
        for index, value in enumerate(data):
            data[index] = value ^ key

        # Create a new filename for the encrypted image
        dirname, filename = os.path.split(self.path)
        encrypted_filename = "encrypted_" + filename

        # Write the encrypted data to a new file
        with open(encrypted_filename, 'wb') as file:
            file.write(data)

        messagebox.showinfo("Success", f"Encryption successful. Encrypted image saved as: {encrypted_filename}")

    def on_decrypt_image(self):
        if not self.path:
            messagebox.showerror("Error", "No file selected.")
            return

        key = self.entry1.get(1.0, END).strip()  
        try:
            key = int(key)  
        except ValueError:
            messagebox.showerror("Error", "Invalid key. Please enter an integer.")
            return

        with open(self.path, 'rb') as file:
            data = bytearray(file.read())

        # XOR decryption (same as encryption)
        for index, value in enumerate(data):
            data[index] = value ^ key

        # Create a new filename for the decrypted image using the original file's name
        dirname, filename = os.path.split(self.path)
        if filename.startswith("encrypted_"):
            decrypted_filename = filename.replace("encrypted_", "decrypted_")
        else:
            decrypted_filename = "decrypted_" + filename

        # Write the decrypted data to a new file
        with open(decrypted_filename, 'wb') as file:
            file.write(data)

        messagebox.showinfo("Success", f"Decryption successful. Decrypted image saved as: {decrypted_filename}")

    def back_to_tools(self):
        # Destroy all widgets in the current frame
        for widget in self.master.winfo_children():
            widget.destroy()
        # Recreate the ToolsPage and pass the username
        HomePage(self.master, username=self.username)
    


if __name__ == "__main__":
    try:
        conn, cursor = initialize_connection()
        root = Tk()
        app = LoginPage(root)
        root.mainloop()
    except Exception as e:
        print(f"Unexpected error: {e}")
        messagebox.showerror("Error", "An unexpected error occurred. Please check the console logs.")

