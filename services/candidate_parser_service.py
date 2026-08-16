import re


class CandidateParserService:
    """
    Extract structured candidate information
    from raw resume text.
    """

    def parse(self, text):
        if not text or not text.strip():
            raise ValueError("Resume text is empty.")

        return {
            "name": self.extract_name(text),
            "email": self.extract_email(text),
            "phone": self.extract_phone(text),
            "linkedin": self.extract_linkedin(text),
            "skills": self.extract_skills(text),
            "education": self.extract_education(text),
            "raw_text": text,
        }

    def extract_name(self, text):
        """
        Extract candidate name from the first few lines.
        """

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        if not lines:
            return None

        # Usually the candidate's name appears
        # within the first few lines.
        for line in lines[:5]:

            # Avoid obvious headings.
            if line.upper() in {
                "RESUME",
                "CURRICULUM VITAE",
                "CV",
            }:
                continue

            # Basic name validation.
            if (
                len(line.split()) >= 2
                and len(line) < 100
                and not "@" in line
                and not "http" in line.lower()
                and not any(char.isdigit() for char in line)
            ):
                return line

        return None

    def extract_email(self, text):
        """
        Extract email address.
        """

        pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"

        match = re.search(pattern, text)

        if match:
            return match.group(0)

        return None


    def extract_phone(self, text):
        """
        Extract Indian/international-style phone numbers,
        including numbers separated by spaces or hyphens.
        """

        pattern = (
            r"(?<!\d)"
            r"(?:\+91[\s-]?)?"
            r"[6-9]\d{4}[\s-]?\d{5}"
            r"(?!\d)"
        )

        match = re.search(pattern, text)

        if match:
            return match.group(0).strip()

        return None

    def extract_linkedin(self, text):
        """
        Extract LinkedIn profile URL.
        Supports both:
        https://linkedin.com/in/username
        and
        linkedin.com/in/username
        """

        pattern = (
            r"(?:https?://)?"
            r"(?:www\.)?"
            r"linkedin\.com/in/[A-Za-z0-9_-]+"
        )

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:
            return match.group(0)

        return None

    def extract_skills(self, text):
        """
        Detect commonly used technical/business skills.
        """

        known_skills = [
            "Python",
            "SQL",
            "Excel",
            "Advanced Excel",
            "Power BI",
            "Tableau",
            "Machine Learning",
            "Deep Learning",
            "Artificial Intelligence",
            "Data Analytics",
            "Data Science",
            "Business Analytics",
            "Business Intelligence",
            "NLP",
            "Natural Language Processing",
            "TensorFlow",
            "PyTorch",
            "Django",
            "Pandas",
            "NumPy",
            "Scikit-learn",
            "Statistics",
            "Data Visualization",
            "Generative AI",
        ]

        text_lower = text.lower()

        found_skills = []

        for skill in known_skills:

            if skill.lower() in text_lower:
                found_skills.append(skill)

        return found_skills

    def extract_education(self, text):
        """
        Extract education-related lines.
        """

        education_keywords = [
            "M.Tech",
            "MTech",
            "MBA",
            "B.Tech",
            "BTech",
            "Bachelor",
            "Master",
            "B.Sc",
            "M.Sc",
            "BCA",
            "MCA",
            "PhD",
            "12th",
            "10th",
        ]

        education_lines = []

        for line in text.splitlines():

            clean_line = line.strip()

            if not clean_line:
                continue

            if any(
                keyword.lower() in clean_line.lower()
                for keyword in education_keywords
            ):
                education_lines.append(clean_line)

        return education_lines


def parse_candidate(text):
    """
    Backward-compatible helper function.
    """

    service = CandidateParserService()

    return service.parse(text)