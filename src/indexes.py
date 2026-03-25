from collections import defaultdict

class JobIndexes:
    def __init__(self):
        self.title_index = defaultdict(list)
        self.company_index = defaultdict(list)
        self.location_index = defaultdict(list)

    def add_job(self, job):
        self.title_index[job.title].append(job)
        self.company_index[job.company].append(job)
        self.location_index[job.location].append(job)

    def search_by_title(self, title):
        return self.title_index.get(title.lower().strip(), [])

    def filter_by_company(self, company):
        return self.company_index.get(company.lower().strip(), [])

    def filter_by_location(self, location):
        return self.location_index.get(location.lower().strip(), [])