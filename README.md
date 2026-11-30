# Smart Classroom Energy Saver

A web-based application developed to monitor classroom energy consumption, calculate electricity costs, and encourage energy-saving practices.

## About the Project

Smart Classroom Energy Saver is a software-based classroom energy monitoring system developed using Python Flask.

The application allows users to monitor classroom occupancy status, manage simulated Light and Fan controls, calculate energy consumption, and estimate electricity bills.

It also provides graphical energy analysis, monthly comparisons, date-wise reports, and smart energy-saving recommendations.

## Features

- Classroom Occupancy Status
- Simulated Light ON/OFF Control
- Simulated Fan ON/OFF Control
- Automatic Energy Consumption Calculation
- Daily Electricity Bill Calculation
- Estimated Monthly Electricity Bill
- Energy Usage History
- Daily Energy Usage Graph
- Smart Energy-Saving Recommendations
- Admin Dashboard and Energy Analytics
- Monthly Energy Comparison
- Date-wise Energy Reports

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming Language |
| Flask | Backend Framework |
| HTML | Web Page Structure |
| CSS | User Interface Design |
| JavaScript | Interactive Functionality |
| SQLite | Database |
| Chart.js | Graphical Representation |

## Project Structure

```text
Smart-Classroom-Energy-Saver/
│
├── app.py
│
├── templates/
│   └── index.html
│
├── static/
│   └── css/
│       └── style.css
│
├── .gitignore
└── README.md
```

## Energy Calculation

The application uses assumed device power ratings:

- Light: 40 Watts
- Fan: 75 Watts

**Energy Consumption Formula:**

Energy (kWh) = Power (Watts) × Time (Hours) / 1000

**Electricity Cost Formula:**

Electricity Cost = Energy Consumption × Unit Rate

## Installation and Execution

### Step 1: Clone the Repository

```bash
git clone https://github.com/swethaft26/Smart-Classroom-Energy-Saver.git
```

### Step 2: Open the Project Folder

```bash
cd Smart-Classroom-Energy-Saver
```

### Step 3: Install Flask

```bash
pip install flask
```

### Step 4: Run the Application

```bash
python app.py
```

### Step 5: Open in Browser

```text
http://127.0.0.1:5000
```

## Database

SQLite is used to store classroom energy consumption records and maintain energy usage history.

## Project Type

Web-Based Application

## Future Enhancements

- IoT-based real-time energy monitoring
- Automatic classroom occupancy detection
- Physical control of electrical devices
- Machine Learning-based energy prediction
- Mobile application integration

## Important Note

This project currently uses simulated Light and Fan controls. It does not directly connect to physical electrical devices or real classroom sensors.

## Author

**Swetha K**

MSc Computer Science

GitHub: https://github.com/swethaft26

## License

This project is currently shared without an open-source license.
