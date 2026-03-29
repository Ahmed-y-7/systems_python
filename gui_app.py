import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
from functions import add_appointment, get_all_appointments, update_appointment_db, delete_appointment_db, get_all_services_db, add_new_service_db, delete_service_db

class AppointmentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Appointment Management System")
        self.root.geometry("700x750")
        self.root.configure(padx=20, pady=20)

        # متغير لحفظ الموعد المختار للتعديل
        self.selected_old_data = None

        # --- قسم الإدخال ---
        frame_input = tk.LabelFrame(root, text="Appointment Details", padx=10, pady=10)
        frame_input.pack(fill="x", pady=10)

        tk.Label(frame_input, text="Name:").grid(row=0, column=0, sticky="w")
        self.entry_name = tk.Entry(frame_input)
        self.entry_name.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        tk.Label(frame_input, text="Date:").grid(row=1, column=0, sticky="w")
        self.entry_date = tk.Entry(frame_input)
        self.entry_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.entry_date.grid(row=1, column=1, sticky="ew", padx=5, pady=5)

        tk.Label(frame_input, text="Time:").grid(row=2, column=0, sticky="w")

        # توليد قائمة الأوقات
        time_values = self.generate_time_slots()

        self.time_combo = ttk.Combobox(frame_input, values=time_values, state="readonly")
        self.time_combo.set("09:00")  # الوقت الافتراضي
        self.time_combo.grid(row=2, column=1, sticky="ew", padx=5, pady=5)

        # خيار تحديد نوع الخدمة (الجديد)
        tk.Label(frame_input, text="Service Type:").grid(row=3, column=0, sticky="w")

        service_frame = tk.Frame(frame_input)
        service_frame.grid(row=3, column=1, sticky="ew", padx=5, pady=5)

        self.service_combo = ttk.Combobox(service_frame, values=get_all_services_db())
        self.service_combo.pack(side="left", fill="x", expand=True)

        # زر إضافة خدمة جديدة
        tk.Button(service_frame, text="➕", command=self.add_new_service_ui, bg="#f1c40f").pack(side="left", padx=2)
        # أضف زر الحذف الأحمر بجانب زر الإضافة
        tk.Button(service_frame, text="🗑️", command=self.remove_service_ui, bg="#e74c3c", fg="white").pack(side="left", padx=2)

        # أزرار الإضافة والتحديث
        btn_frame = tk.Frame(frame_input)
        btn_frame.grid(row=4, columnspan=2, pady=10)
        
        self.btn_save = tk.Button(btn_frame, text="➕ Save New", command=self.save_app, bg="#2ecc71", fg="white", width=15)
        self.btn_save.pack(side="left", padx=5)
        
        self.btn_update = tk.Button(btn_frame, text="🔄 Update Selected", command=self.apply_update, bg="#3498db", fg="white", width=15)
        self.btn_update.pack(side="left", padx=5)

        tk.Label(frame_input, text="Status:").grid(row=5, column=0, sticky="w")
        self.status_combo = ttk.Combobox(frame_input, values=["Pending", "Completed", "Canceled"])
        self.status_combo.set("Pending")
        self.status_combo.grid(row=5, column=1, sticky="ew", padx=5, pady=5)

       

        # --- جدول العرض ---
        self.tree = ttk.Treeview(root, columns=("ID", "Name", "Date", "Time", "Service", "Status"), show='headings')
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Date", text="Date")
        self.tree.heading("Time", text="Time")
        self.tree.heading("Service", text="Service Type")
        self.tree.heading("Status", text="Status")
        self.tree.column("ID", width=50)
        self.tree.pack(fill="both", expand=True)

        # --- أزرار التحكم السفلى ---
        frame_ctrl = tk.Frame(root)
        frame_ctrl.pack(pady=10)
        
        tk.Button(frame_ctrl, text="📝 Edit Selected", command=self.load_to_edit).pack(side="left", padx=5)
        tk.Button(frame_ctrl, text="🗑️ Delete Selected", command=self.delete_app, bg="#e74c3c", fg="white").pack(side="left", padx=5)
        # تعديل قسم البحث لإضافة زر "عرض الكل"
        frame_search = tk.Frame(root)
        frame_search.pack(fill="x", pady=5)

        tk.Label(frame_search, text="🔍 Search:").pack(side="left")
        self.entry_search = tk.Entry(frame_search)
        self.entry_search.pack(side="left", fill="x", expand=True, padx=5)
        self.entry_search.bind("<KeyRelease>", lambda e: self.refresh_list())

    # زر عرض جميع العملاء (الجديد)
        tk.Button(frame_search, text="👥 Show All", command=self.show_all_customers, bg="#9b59b6", fg="white").pack(side="left", padx=5)

    def save_app(self):
        res = add_appointment(self.entry_name.get(), self.entry_date.get(), self.time_combo.get(), self.service_combo.get(), self.status_combo.get())
        messagebox.showinfo("System", res)
        self.refresh_list()

    def load_to_edit(self):
        """تحميل بيانات الموعد المختار إلى الخانات لتعديلها"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("System", "Please select an appointment to edit")
            return
        
        values = self.tree.item(selected)['values']
        # تعبئة الخانات بالبيانات القديمة
        self.entry_name.delete(0, tk.END); self.entry_name.insert(0, values[1])
        self.entry_date.delete(0, tk.END); self.entry_date.insert(0, values[2])
        self.time_combo.set(values[3])
        self.service_combo.set(values[4])
        self.status_combo.set(values[5])
        
        # حفظ الـ ID للبحث عنه في SQL عند التحديث
        self.selected_appointment_id = values[0]

    def apply_update(self):
        # التأكد من أن المستخدم اختار موعداً أولاً
        if not hasattr(self, 'selected_appointment_id'):
            messagebox.showwarning("تنبيه", "يرجى اختيار موعد والضغط على 'Edit Selected' أولاً")
            return
        
        # جلب القيم الجديدة من الواجهة
        name = self.entry_name.get()
        date = self.entry_date.get()
        time = self.time_combo.get()
        service = self.service_combo.get()
        status = self.status_combo.get() # القيمة الجديدة للحالة
        
        # إرسال البيانات للدالة في functions.py
        res = update_appointment_db(self.selected_appointment_id, name, date, time, service, status)
        
        messagebox.showinfo("النظام", res)
        self.selected_appointment_id = None # تصغير المتغير بعد التحديث
        self.refresh_list() # تحديث الجدول لرؤية اللون الجديد

    def refresh_list(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        
        # تعريف الألوان
        self.tree.tag_configure('Completed', background='#c8e6c9') # أخضر فاتح
        self.tree.tag_configure('Canceled', background='#ffcdd2')  # أحمر فاتح
        self.tree.tag_configure('Pending', background='#fff9c4')   # أصفر فاتح

        query = self.entry_search.get().lower()
        for app in get_all_appointments():
            if query in app['name'].lower():
                # إدراج الصف مع التاج الخاص بحالته
                self.tree.insert("", tk.END, values=(app['id'], app['name'], app['date'], app['time'], app['service'], app['status']),
                                 tags=(app['status'],))
    def delete_app(self):
        selected = self.tree.selection()
        if selected:
            values = self.tree.item(selected)['values']
            delete_appointment_db(values[1], values[2], values[3])  # name, date, time
            self.refresh_list()
            messagebox.showinfo("System", "Deleted!")

    def add_new_service_ui(self):
        from tkinter import simpledialog
        new_service = simpledialog.askstring("New Service", "Enter the name of the new service:")
        if new_service:
            success = add_new_service_db(new_service)
            if success:
                # تحديث القائمة المنسدلة فوراً
                self.service_combo['values'] = get_all_services_db()
                messagebox.showinfo("System", f"Service '{new_service}' added successfully!")
            else:
                messagebox.showerror("Error", "Failed to add service. It might already exist.")

    def remove_service_ui(self):
        selected_service = self.service_combo.get()
        
        # منع حذف الخدمات الأساسية أو إذا كانت الخانة فارغة
        if not selected_service:
            messagebox.showwarning("Warning", "Please select a service from the list to delete.")
            return
            
        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete the service: '{selected_service}'?")
        if confirm:
            success = delete_service_db(selected_service)
            if success:
                # تحديث القائمة المنسدلة
                new_list = get_all_services_db()
                self.service_combo['values'] = new_list
                if new_list:
                    self.service_combo.set(new_list[0]) # العودة لأول خدمة في القائمة
                else:
                    self.service_combo.set("")
                messagebox.showinfo("Success", "Service deleted successfully.")
            else:
                messagebox.showerror("Error", "Could not delete the service.")

    def show_all_customers(self):
        # 1. مسح نص البحث في الخانة
        self.entry_search.delete(0, tk.END)

        # 2. استدعاء دالة التحديث لجلب كل البيانات
        self.refresh_list()

        # 3. رسالة اختيارية في شريط الحالة (إذا أردت)
        messagebox.showinfo("System", "All registered customers are now displayed.")

        # حساب عدد العملاء
        all_apps = get_all_appointments()
        count = len(all_apps)

        messagebox.showinfo("Database Summary", f"Total registered appointments: {count}")

    def generate_time_slots(self):
        slots = []
        for hour in range(8, 23):  # من الساعة 8 صباحاً حتى 10 مساءً
            for minute in ["00", "30"]:
                slots.append(f"{hour:02d}:{minute}")
        return slots

if __name__ == "__main__":
    from functions import create_table
    create_table()
    root = tk.Tk()
    app = AppointmentApp(root)
    root.mainloop()