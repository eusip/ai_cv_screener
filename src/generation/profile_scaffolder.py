"""Profile scaffolding module."""

import random
from typing import List, Dict, Any
import faker


class ProfileScaffolder:
    """Use Faker to produce a varied, reproducible profile skeleton for the LLM."""
    
    def __init__(self, seed: int):
        """Initialize the profile scaffolder with a seed for reproducibility.
        
        Args:
            seed: Random seed for reproducible generation
        """
        self.seed = seed
        self.fake = faker.Faker()
        self.fake.seed_instance(seed)
        random.seed(seed)
    
    def build(self, role: str, language_pool: List[str]) -> Dict[str, Any]:
        """Build a profile skeleton with all placeholders the prompt expects.
        
        Args:
            role: Target role for the CV
            language_pool: List of programming languages to choose from
            
        Returns:
            Dictionary with profile placeholders
        """
        # Generate basic personal info
        first_name = self.fake.first_name()
        last_name = self.fake.last_name()
        full_name = f"{first_name} {last_name}"
        
        # Generate contact information
        email = self.fake.email()
        phone = self.fake.phone_number()
        location = f"{self.fake.city()}, {self.fake.country()}"
        
        # Generate links
        links = {
            "linkedin": f"https://linkedin.com/in/{first_name.lower()}{last_name.lower()}",
            "github": f"https://github.com/{first_name.lower()}{last_name.lower()}",
            "portfolio": f"https://{first_name.lower()}{last_name.lower()}.dev"
        }
        
        # Generate skills
        num_languages = random.randint(2, 5)
        selected_languages = random.sample(language_pool, min(num_languages, len(language_pool)))
        
        core_skills = selected_languages[:2]
        secondary_skills = selected_languages[2:] if len(selected_languages) > 2 else []
        
        # Add some generic technical skills
        tech_skills = ["Git", "Docker", "CI/CD", "REST APIs", "Microservices"]
        additional_skills = random.sample(tech_skills, random.randint(2, 4))
        secondary_skills.extend(additional_skills)
        
        # Generate experience
        num_jobs = random.randint(2, 4)
        experiences = []
        current_year = 2025
        
        for i in range(num_jobs):
            start_year = current_year - random.randint(1, 10)
            end_year = start_year + random.randint(1, 5) if i < num_jobs - 1 else "Present"
            
            company = self.fake.company()
            title = role if i == 0 else self._get_related_role(role)
            
            experiences.append({
                "title": title,
                "company": company,
                "start_date": f"{start_year}-01-01",
                "end_date": f"{end_year}-01-01" if end_year != "Present" else "Present",
                "location": self.fake.city(),
                "responsibilities": self._generate_responsibilities(title, company)
            })
        
        # Generate education
        education_focus = random.choice(["Computer Science", "Software Engineering", "Information Technology", "Data Science"])
        degree = random.choice(["B.S.", "M.S.", "B.A.", "M.A."])
        
        education = {
            "degree": degree,
            "field": education_focus,
            "institution": self.fake.company() + " University",  # Using company name as university
            "start_date": f"{current_year - random.randint(4, 10)}-09-01",
            "end_date": f"{current_year - random.randint(0, 3)}-05-01",
            "gpa": round(random.uniform(3.0, 4.0), 2)
        }
        
        # Generate seniority level
        seniority = random.choice(["Entry", "Mid", "Senior", "Lead"])
        
        return {
            "id": f"cv_{self.seed}_{hash(full_name) % 10000:04d}",
            "name": full_name,
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "phone": phone,
            "location": location,
            "links": links,
            "target_role": role,
            "seniority": seniority,
            "languages": selected_languages,
            "skills_core": core_skills,
            "skills_secondary": secondary_skills,
            "education_focus": education_focus,
            "education": education,
            "experiences": experiences,
            "summary": f"Experienced {role} with expertise in {', '.join(core_skills)} and a passion for building scalable solutions."
        }
    
    def _get_related_role(self, base_role: str) -> str:
        """Get a related role based on the base role."""
        related_roles = {
            "Software Engineer": ["Junior Developer", "Backend Developer", "Frontend Developer", "Full Stack Developer"],
            "Data Scientist": ["Data Analyst", "Machine Learning Engineer", "Research Scientist"],
            "DevOps Engineer": ["Systems Administrator", "Cloud Engineer", "Site Reliability Engineer"],
            "Product Manager": ["Project Manager", "Technical Product Manager", "Product Owner"],
            "UX Designer": ["UI Designer", "Product Designer", "Interaction Designer"],
            "Security Engineer": ["Security Analyst", "Information Security Specialist"],
            "Frontend Developer": ["Web Developer", "UI Developer", "JavaScript Developer"],
            "Fullstack Developer": ["Software Developer", "Web Application Developer"]
        }
        
        options = related_roles.get(base_role, [base_role])
        return random.choice(options)
    
    def _generate_responsibilities(self, title: str, company: str) -> List[str]:
        """Generate realistic responsibilities for a role at a company."""
        base_responsibilities = [
            f"Developed and maintained applications using relevant technologies at {company}",
            f"Collaborated with cross-functional teams to deliver high-quality software solutions",
            f"Participated in code reviews and mentored junior developers",
            f"Optimized application performance and improved user experience",
            f"Implemented automated testing and CI/CD pipelines",
            f"Documented technical specifications and user guides"
        ]
        
        # Add role-specific responsibilities
        role_specific = {
            "Software Engineer": [
                "Designed and implemented RESTful APIs",
                "Worked with microservices architecture",
                "Implemented database schemas and optimized queries"
            ],
            "Data Scientist": [
                "Built machine learning models to solve business problems",
                "Analyzed large datasets to extract actionable insights",
                "Created data visualizations for stakeholder presentations"
            ],
            "DevOps Engineer": [
                "Managed cloud infrastructure using Infrastructure as Code",
                "Implemented monitoring and alerting systems",
                "Ensured system security and compliance"
            ],
            "Product Manager": [
                "Defined product roadmap and prioritized features",
                "Conducted user research and market analysis",
                "Managed product lifecycle from conception to launch"
            ]
        }
        
        responsibilities = base_responsibilities.copy()
        role_responsibilities = role_specific.get(title, [])
        if role_responsibilities:
            responsibilities.extend(random.sample(role_responsibilities, min(2, len(role_responsibilities))))
        
        return random.sample(responsibilities, random.randint(3, 5))