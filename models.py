class Appointment:
    def __init__(self, name, date, time, service):
        self.name = name
        self.date = date
        self.time = time
        self.service = service

    def to_dict(self):
        """Convert the object to a dictionary to be saved in a file  JSON"""
        return {
            "name": self.name,
            "date": self.date,
            "time": self.time,
            "service": self.service
        }