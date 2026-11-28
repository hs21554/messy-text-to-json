from typing import Optional, List  # Optional = value can be missing, List = a list of items
from pydantic import BaseModel, model_validator  # BaseModel = base for our model, model_validator = our own check


class Extracted(BaseModel):  # This class describes the shape of the JSON we want
    job_title: Optional[str] = None  # Job title like "Python Developer"; None if the text doesn't say
    company: Optional[str] = None  # Name of the hiring company
    location: Optional[str] = None  # City or place of the job
    employment_type: Optional[str] = None  # full-time, part-time, contract, internship
    salary_min: Optional[int] = None  # Lowest salary as a whole number (no commas)
    salary_max: Optional[int] = None  # Highest salary as a whole number
    currency: Optional[str] = None  # Money code like PKR or USD
    skills: Optional[List[str]] = None  # List of skills like ["Flask", "SQL"]
    contact_email: Optional[str] = None  # Email address to apply

    @model_validator(mode="after")  # Run this check after all fields are filled
    def check_salary(self):  # Our own rule: min salary can't be bigger than max
        if self.salary_min is not None and self.salary_max is not None:  # Only compare if both salaries exist
            if self.salary_min > self.salary_max:  # If min is bigger than max, data is wrong
                raise ValueError("salary_min cannot be greater than salary_max")  # Fail validation, so retry starts
        return self  # Everything is fine, return the object