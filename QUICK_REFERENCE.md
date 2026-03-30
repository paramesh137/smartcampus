# SmartCampus+ Quick Reference Card

## 🎓 Quick Start

### 1. Start the Server
**Windows:**
```
start.bat
```

**Linux/Mac:**
```
bash start.sh
```

### 2. Open in Browser
- Click `index.html` or open `file:///path/to/index.html`

### 3. Login
| Role | Email | Password |
|------|-------|----------|
| Student | student@campus.edu | student123 |
| Admin | admin@campus.edu | admin123 |

---

## 📊 Admin Panel Features at a Glance

### Dashboard (Home)
- Key metrics (students, attendance, assignments)
- Low attendance alerts
- Quick action buttons
- Visual charts

### Student Management
- ➕ Add new students
- 👀 View all students
- ✏️ Edit details (coming soon)
- 🗑️ Delete students

### Marks
- View student marks by subject
- Update individual marks
- Auto-calculate grades
- View analytics

### Attendance
- ✓ Mark bulk attendance
- Select subject
- Set status (Present/Absent/Late)
- Quick multi-select

### Assignments
- ➕ Create assignments
- 📋 View all assignments
- ✏️ Edit assignments
- 📊 Track submission status
- 🗑️ Delete assignments

### Notices
- 📢 Post announcements
- 🏷️ Categorize (Exam/Event/General/Holiday)
- ✏️ Edit notices
- 🗑️ Delete notices

### Reports
- 📈 Attendance charts
- 📊 Marks distribution
- 📉 Campus summary
- 📥 Download statistics

---

## 🎯 Common Tasks

### Add a New Student
1. Go to **Students**
2. Click **➕ Add Student**
3. Fill:
   - Student ID: `CS2024007`
   - Name: `Full Name`
   - Email: `student@email.com`
   - Department: `Computer Science`
4. Click **Add Student**

### Mark Attendance
1. Go to **Attendance**
2. Select **Subject**: `Data Structures`
3. Choose **Status**: `Present`
4. ☑️ Check students
5. Click **Mark Attendance**

### Update Marks
1. Go to **Marks**
2. Select **Student**
3. Update scores in fields
4. Click **Save**
5. Grades auto-calculate

### Create Assignment
1. Go to **Assignments**
2. Click **➕ Create Assignment**
3. Fill:
   - Subject: `DS`
   - Title: `Binary Tree`
   - Due Date: `2026-04-15`
4. Click **Create**

### Post Notice
1. Go to **Notices**
2. Click **➕ Post Notice**
3. Fill:
   - Title: `Exam Schedule`
   - Content: `...`
   - Category: `exam`
4. Click **Post**

### View Reports
1. Go to **Reports**
2. See charts and statistics
3. View student attendance table
4. Download data (features available)

---

## 🔑 Keyboard Shortcuts

| Action | Keys |
|--------|------|
| Open Developer Tools | F12 |
| Refresh Page | F5 |
| Open Browser Console | Ctrl+Shift+J |
| Toggle Dark Mode | (built-in) |

---

## 🖼️ UI Color Guide

| Color | Meaning | Usage |
|-------|---------|-------|
| 🟣 Purple | Primary | Headers, buttons |
| 🔵 Cyan | Accent | Links, highlights |
| 🟢 Green | Success | Completed, passing |
| 🟡 Amber | Warning | Pending, caution |
| 🔴 Red | Danger | Error, critical |

---

## 🗂️ Database Tables

| Table | Purpose |
|-------|---------|
| students | Student profiles |
| attendance | Attendance records |
| marks | Subject marks |
| assignments | Course assignments |
| notices | Announcements |
| admins | Admin accounts |

---

## 🌐 API Base URL
```
http://localhost:5000/api
```

### Common Endpoints
```
GET  /students                    List students
POST /students                    Add student
GET  /marks/<id>                  Get marks
PUT  /marks/<id>                  Update marks
GET  /attendance                  Get attendance
POST /attendance                  Mark attendance
GET  /notices                     Get notices
POST /notices                     Post notice
```

---

## ⚙️ System Requirements

### Minimum:
- Python 3.7+
- 100MB disk space
- 512MB RAM

### Recommended:
- Python 3.8+
- 500MB disk space
- 1GB RAM
- Modern browser (Chrome, Firefox)

---

## 📦 Dependencies

```
flask              Web framework
flask-cors         CORS support
opencv-python      Image processing
numpy              Numerical computing
Pillow             Image library
```

### Install All:
```bash
pip install flask flask-cors opencv-python numpy Pillow
```

---

## 🐛 Troubleshooting

### Can't Login?
- Check spelling of email/password
- Try demo accounts first
- Clear browser cache
- Check if server is running

### Page Won't Load?
- Refresh (F5)
- Clear cache (Ctrl+Shift+Delete)
- Check console (F12)
- Verify server port 5000 is free

### Data Not Saving?
- Check internet connection
- Verify backend is running
- Check browser console for errors
- Try refreshing page

### Style Issues?
- Hard refresh (Ctrl+Shift+R)
- Clear CSS cache
- Check browser compatibility
- Try different browser

---

## 📱 Mobile Access

✅ **Responsive Design Supported**

The app works on:
- 📱 Phones (vertical & horizontal)
- 📱 Tablets
- 💻 Desktops

Best experience: **Desktop with 1920x1080 or larger**

---

## 🔒 Security Tips

1. ✅ Use strong passwords
2. ✅ Don't share login credentials
3. ✅ Logout when finished
4. ✅ Use HTTPS in production
5. ✅ Regular data backups
6. ✅ Keep system updated

---

## 📞 Emergency Contacts

### System Issues
1. Check browser console (F12)
2. Verify server logs
3. Restart server
4. Clear browser cache

### Data Issues
1. Check database file exists
2. Verify permissions
3. Backup data regularly
4. Restore from backup if needed

---

## 📚 Complete Guides

For detailed information, see:
- **ADMIN_PANEL_GUIDE.md** - Complete feature guide
- **CHANGELOG.md** - What's new in v2.0
- **README.md** - Original documentation

---

## 🎯 Pro Tips

1. 📊 **Use bulk operations** - Mark attendance for 50+ students at once
2. 📥 **Download reports** - CSV export available
3. 🔍 **Monitor alerts** - Check low attendance daily
4. 💾 **Backup regularly** - Save database copies
5. ⏰ **Schedule tasks** - Plan bulk operations off-peak
6. 📈 **Review reports** - Check analytics weekly
7. 🎓 **Keep records** - Don't delete old data
8. 👥 **Use team** - Share admin duties

---

## ❓ FAQ

**Q: Can students edit their marks?**  
A: No, only admins can update marks.

**Q: Can I delete a notice?**  
A: Yes, admins can delete notices.

**Q: How many students can I add?**  
A: Unlimited (depends on storage).

**Q: Is data automatically saved?**  
A: Yes, immediately on submit.

**Q: Can I recover deleted data?**  
A: Yes, if you have backups.

**Q: What's the attendance limit?**  
A: No limit, tracks all records.

**Q: Can I export all data?**  
A: CSV export available for reports.

**Q: Is there a mobile app?**  
A: Coming in future versions.

---

## 🌟 Version Info

- **Current Version**: 2.0.0
- **Release**: March 25, 2026
- **Status**: Production Ready ✅
- **Last Update**: March 25, 2026

---

## 📝 Notes

- System uses SQLite (file-based database)
- All data stored in `smartcampus.db`
- Backend runs on port 5000
- Responsive design - works on all screens
- No external dependencies on production server

---

**Happy Teaching! 🎓**  
SmartCampus+ v2.0 - AI-Powered Campus Management
