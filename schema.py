from typing import Optional, List
from pydantic import BaseModel, model_validator


class Extracted(BaseModel):
    job_title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    employment_type: Optional[str] = None  # full-time, part-time, contract, internship
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    currency: Optional[str] = None  # PKR, USD
    skills: Optional[List[str]] = None
    contact_email: Optional[str] = None

    # Salary check: min kabhi max se bara nahi ho sakta
    @model_validator(mode="after")
    def check_salary(self):
        if self.salary_min is not None and self.salary_max is not None:
            if self.salary_min > self.salary_max:
                raise ValueError("salary_min cannot be greater than salary_max")
        return self