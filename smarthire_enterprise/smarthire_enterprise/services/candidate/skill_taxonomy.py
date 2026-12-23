"""Enterprise skill taxonomy, alias resolution, extraction, and similarity engine."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from smarthire_enterprise.models.candidate import CandidateSkill
from smarthire_enterprise.models.enums import ProficiencyLevel, SkillCategory


@dataclass(frozen=True, slots=True)
class SkillDefinition:
    """Canonical skill entry in the enterprise taxonomy."""

    canonical_name: str
    display_name: str
    category: SkillCategory
    aliases: tuple[str, ...] = ()
    parent_skills: tuple[str, ...] = ()
    related_skills: tuple[str, ...] = ()


_DEFAULT_DEFINITIONS: tuple[SkillDefinition, ...] = (
    # Programming Languages
    SkillDefinition("python", "Python", SkillCategory.TECHNICAL, ("py", "python3", "python 3"), (), ("django", "fastapi", "flask", "pandas")),
    SkillDefinition("typescript", "TypeScript", SkillCategory.TECHNICAL, ("ts", "type script"), ("javascript",), ("react", "node.js", "angular")),
    SkillDefinition("javascript", "JavaScript", SkillCategory.TECHNICAL, ("js", "ecmascript", "es6", "es2022"), (), ("typescript", "react", "node.js")),
    SkillDefinition("java", "Java", SkillCategory.TECHNICAL, ("jdk", "jvm", "java 17", "java 21"), (), ("spring boot", "maven", "gradle")),
    SkillDefinition("go", "Go", SkillCategory.TECHNICAL, ("golang", "go lang"), (), ("docker", "kubernetes", "grpc")),
    SkillDefinition("rust", "Rust", SkillCategory.TECHNICAL, ("rust-lang", "cargo"), (), ("webassembly", "systems programming")),
    SkillDefinition("c++", "C++", SkillCategory.TECHNICAL, ("cpp", "c/c++"), (), ("c", "cmake")),
    SkillDefinition("c#", "C#", SkillCategory.TECHNICAL, ("csharp", "dotnet", ".net"), (), ("asp.net", "azure")),
    SkillDefinition("sql", "SQL", SkillCategory.TECHNICAL, ("structured query language", "tsql", "plsql"), (), ("postgresql", "mysql", "sqlite")),
    SkillDefinition("bash", "Bash", SkillCategory.TECHNICAL, ("shell", "shell scripting", "sh", "zsh"), (), ("linux", "docker")),

    # Frameworks & Libraries
    SkillDefinition("fastapi", "FastAPI", SkillCategory.FRAMEWORK, ("fast api",), ("python",), ("pydantic", "uvicorn", "sqlalchemy")),
    SkillDefinition("django", "Django", SkillCategory.FRAMEWORK, ("django rest framework", "drf"), ("python",), ("postgresql", "celery")),
    SkillDefinition("flask", "Flask", SkillCategory.FRAMEWORK, ("flask-restful",), ("python",), ("sqlalchemy", "jinja2")),
    SkillDefinition("react", "React", SkillCategory.FRAMEWORK, ("reactjs", "react.js", "react 18", "react 19"), ("javascript", "typescript"), ("next.js", "redux", "tailwind css")),
    SkillDefinition("next.js", "Next.js", SkillCategory.FRAMEWORK, ("nextjs",), ("react", "typescript"), ("vercel", "tailwind css")),
    SkillDefinition("node.js", "Node.js", SkillCategory.FRAMEWORK, ("nodejs", "node"), ("javascript", "typescript"), ("express.js", "nestjs")),
    SkillDefinition("express.js", "Express.js", SkillCategory.FRAMEWORK, ("express", "expressjs"), ("node.js",), ("prisma", "rest api")),
    SkillDefinition("spring boot", "Spring Boot", SkillCategory.FRAMEWORK, ("spring", "springboot"), ("java",), ("microservices", "kafka")),
    SkillDefinition("pydantic", "Pydantic", SkillCategory.FRAMEWORK, ("pydantic v2",), ("python",), ("fastapi",)),
    SkillDefinition("sqlalchemy", "SQLAlchemy", SkillCategory.FRAMEWORK, ("sql alchemy",), ("python", "sql"), ("alembic", "postgresql")),
    SkillDefinition("tailwind css", "Tailwind CSS", SkillCategory.FRAMEWORK, ("tailwindcss", "tailwind"), (), ("react", "css")),
    SkillDefinition("graphql", "GraphQL", SkillCategory.FRAMEWORK, ("gql", "apollo"), (), ("rest api", "typescript")),

    # Cloud & DevOps
    SkillDefinition("docker", "Docker", SkillCategory.CLOUD_DEVOPS, ("dockerfile", "containerization", "containers"), (), ("kubernetes", "ci/cd")),
    SkillDefinition("kubernetes", "Kubernetes", SkillCategory.CLOUD_DEVOPS, ("k8s", "helm", "kubectl"), ("docker",), ("terraform", "aws", "prometheus")),
    SkillDefinition("aws", "AWS", SkillCategory.CLOUD_DEVOPS, ("amazon web services", "ec2", "s3", "lambda"), (), ("terraform", "docker", "kubernetes")),
    SkillDefinition("gcp", "Google Cloud Platform", SkillCategory.CLOUD_DEVOPS, ("google cloud", "gke", "bigquery"), (), ("kubernetes", "terraform")),
    SkillDefinition("azure", "Microsoft Azure", SkillCategory.CLOUD_DEVOPS, ("azure cloud", "aks"), (), ("c#", "terraform")),
    SkillDefinition("terraform", "Terraform", SkillCategory.CLOUD_DEVOPS, ("iac", "infrastructure as code", "hcl"), (), ("aws", "gcp", "kubernetes")),
    SkillDefinition("ci/cd", "CI/CD", SkillCategory.CLOUD_DEVOPS, ("github actions", "gitlab ci", "jenkins", "cicd"), (), ("docker", "pytest")),
    SkillDefinition("linux", "Linux", SkillCategory.CLOUD_DEVOPS, ("ubuntu", "debian", "centos", "rhel"), (), ("bash", "docker")),
    SkillDefinition("nginx", "Nginx", SkillCategory.CLOUD_DEVOPS, ("reverse proxy",), ("linux",), ("docker",)),

    # Data & AI
    SkillDefinition("machine learning", "Machine Learning", SkillCategory.DATA_AI, ("ml", "statistical learning"), ("python",), ("scikit-learn", "pytorch", "tensorflow")),
    SkillDefinition("deep learning", "Deep Learning", SkillCategory.DATA_AI, ("dl", "neural networks"), ("machine learning",), ("pytorch", "tensorflow")),
    SkillDefinition("nlp", "Natural Language Processing", SkillCategory.DATA_AI, ("natural language processing", "text mining"), ("machine learning",), ("transformers", "spacy")),
    SkillDefinition("scikit-learn", "scikit-learn", SkillCategory.DATA_AI, ("sklearn",), ("python", "machine learning"), ("numpy", "pandas")),
    SkillDefinition("pytorch", "PyTorch", SkillCategory.DATA_AI, ("torch",), ("python", "deep learning"), ("numpy", "transformers")),
    SkillDefinition("tensorflow", "TensorFlow", SkillCategory.DATA_AI, ("tf", "keras"), ("python", "deep learning"), ("numpy",)),
    SkillDefinition("pandas", "Pandas", SkillCategory.DATA_AI, ("pd", "dataframes"), ("python",), ("numpy", "sql")),
    SkillDefinition("numpy", "NumPy", SkillCategory.DATA_AI, ("np",), ("python",), ("pandas", "scipy")),
    SkillDefinition("apache spark", "Apache Spark", SkillCategory.DATA_AI, ("pyspark", "spark"), (), ("kafka", "airflow")),
    SkillDefinition("apache kafka", "Apache Kafka", SkillCategory.DATA_AI, ("kafka",), (), ("microservices", "apache spark")),

    # Databases & Storage
    SkillDefinition("postgresql", "PostgreSQL", SkillCategory.TOOL, ("postgres", "psql"), ("sql",), ("sqlalchemy", "prisma")),
    SkillDefinition("mysql", "MySQL", SkillCategory.TOOL, ("mariadb",), ("sql",), ("postgresql",)),
    SkillDefinition("sqlite", "SQLite", SkillCategory.TOOL, ("sqlite3",), ("sql",), ("prisma", "sqlalchemy")),
    SkillDefinition("redis", "Redis", SkillCategory.TOOL, ("redis cache",), (), ("celery", "docker")),
    SkillDefinition("mongodb", "MongoDB", SkillCategory.TOOL, ("mongo", "nosql"), (), ("node.js",)),
    SkillDefinition("elasticsearch", "Elasticsearch", SkillCategory.TOOL, ("elastic", "opensearch"), (), ("kibana",)),

    # Testing & Quality
    SkillDefinition("pytest", "pytest", SkillCategory.TOOL, ("py.test",), ("python",), ("ci/cd", "coverage")),
    SkillDefinition("vitest", "Vitest", SkillCategory.TOOL, ("jest",), ("typescript",), ("react",)),
    SkillDefinition("playwright", "Playwright", SkillCategory.TOOL, ("cypress", "selenium"), (), ("ci/cd",)),
    SkillDefinition("git", "Git", SkillCategory.TOOL, ("github", "gitlab", "version control"), (), ("ci/cd",)),

    # Domain & Architecture
    SkillDefinition("rest api", "REST API", SkillCategory.DOMAIN, ("restful", "rest apis", "openapi", "swagger"), (), ("fastapi", "express.js")),
    SkillDefinition("microservices", "Microservices", SkillCategory.DOMAIN, ("distributed systems", "service-oriented"), (), ("docker", "kubernetes", "apache kafka")),
    SkillDefinition("system design", "System Design", SkillCategory.DOMAIN, ("architecture", "scalable systems"), (), ("microservices", "redis")),
    SkillDefinition("agile", "Agile", SkillCategory.DOMAIN, ("scrum", "kanban"), (), ("jira", "leadership")),
    SkillDefinition("security", "Application Security", SkillCategory.DOMAIN, ("appsec", "owasp", "rbac", "oauth2", "jwt"), (), ("rest api",)),

    # Soft Skills
    SkillDefinition("leadership", "Technical Leadership", SkillCategory.SOFT, ("team lead", "mentoring", "mentorship"), (), ("communication", "agile")),
    SkillDefinition("communication", "Communication", SkillCategory.SOFT, ("stakeholder management", "cross-functional"), (), ("leadership",)),
    SkillDefinition("problem solving", "Problem Solving", SkillCategory.SOFT, ("analytical thinking", "debugging"), (), ()),
)


class SkillTaxonomyService:
    """Normalizes, categorizes, extracts, and compares candidate and job skills."""

    def __init__(self, definitions: tuple[SkillDefinition, ...] = _DEFAULT_DEFINITIONS) -> None:
        self._by_canonical: dict[str, SkillDefinition] = {}
        self._alias_map: dict[str, str] = {}
        for defn in definitions:
            self.register_skill(defn)

    def register_skill(self, definition: SkillDefinition) -> None:
        """Register or update a canonical skill and its aliases."""
        key = definition.canonical_name.strip().lower()
        self._by_canonical[key] = definition
        self._alias_map[key] = key
        self._alias_map[definition.display_name.strip().lower()] = key
        for alias in definition.aliases:
            self._alias_map[alias.strip().lower()] = key

    def normalize(self, raw_skill: str) -> str:
        """Resolve a raw skill string or alias to its canonical lowercase name."""
        cleaned = re.sub(r"\s+", " ", raw_skill.strip().lower())
        return self._alias_map.get(cleaned, cleaned)

    def get_definition(self, raw_skill: str) -> SkillDefinition | None:
        """Return SkillDefinition if known in taxonomy, else None."""
        canonical = self.normalize(raw_skill)
        return self._by_canonical.get(canonical)

    def categorize(self, raw_skill: str) -> SkillCategory:
        """Return the SkillCategory for a skill, defaulting to TECHNICAL."""
        defn = self.get_definition(raw_skill)
        return defn.category if defn else SkillCategory.TECHNICAL

    def display_name(self, raw_skill: str) -> str:
        """Return proper display name for a skill."""
        defn = self.get_definition(raw_skill)
        return defn.display_name if defn else raw_skill.strip()

    def get_related_skills(self, raw_skill: str) -> list[str]:
        """Return canonical names of parent and related skills."""
        defn = self.get_definition(raw_skill)
        if not defn:
            return []
        combined = list(dict.fromkeys([*defn.parent_skills, *defn.related_skills]))
        return [s for s in combined if s in self._by_canonical]

    def compute_taxonomy_similarity(self, skill_a: str, skill_b: str) -> float:
        """Compute semantic similarity in [0.0, 1.0] between two skills using taxonomy graph."""
        ca = self.normalize(skill_a)
        cb = self.normalize(skill_b)
        if ca == cb:
            return 1.0

        def_a = self._by_canonical.get(ca)
        def_b = self._by_canonical.get(cb)
        if not def_a or not def_b:
            return 0.0

        # Direct parent-child relationship
        if cb in def_a.parent_skills or ca in def_b.parent_skills:
            return 0.65

        # Direct related skill
        if cb in def_a.related_skills or ca in def_b.related_skills:
            return 0.45

        # Same category fallback
        if def_a.category == def_b.category:
            return 0.15

        return 0.0

    def extract_from_text(self, text: str) -> list[str]:
        """Extract canonical skill names mentioned in unstructured text."""
        if not text:
            return []
        lower_text = text.lower()
        found: list[str] = []
        seen: set[str] = set()

        # Sort aliases longest-first to match multi-word skills before single tokens
        sorted_aliases = sorted(self._alias_map.items(), key=lambda kv: len(kv[0]), reverse=True)
        for alias, canonical in sorted_aliases:
            if canonical in seen:
                continue
            escaped = re.escape(alias)
            # Word-boundary-aware match allowing punctuation like c++, c#, .net
            pattern = rf"(?<![a-z0-9_]){escaped}(?![a-z0-9_])"
            if re.search(pattern, lower_text):
                seen.add(canonical)
                found.append(canonical)
        return found

    def merge_candidate_skills(
        self,
        existing: list[CandidateSkill],
        incoming: list[CandidateSkill],
    ) -> list[CandidateSkill]:
        """Merge incoming skills into existing list, keeping highest proficiency and max years."""
        merged: dict[str, CandidateSkill] = {}
        for skill in [*existing, *incoming]:
            canonical = self.normalize(skill.name)
            category = self.categorize(canonical)
            display = self.display_name(canonical)
            if canonical not in merged:
                merged[canonical] = CandidateSkill(
                    name=display,
                    canonical_name=canonical,
                    category=category,
                    proficiency=skill.proficiency,
                    years_used=skill.years_used,
                    verified=skill.verified,
                )
            else:
                prev = merged[canonical]
                best_prof = (
                    skill.proficiency
                    if skill.proficiency.weight > prev.proficiency.weight
                    else prev.proficiency
                )
                merged[canonical] = CandidateSkill(
                    id=prev.id,
                    name=display,
                    canonical_name=canonical,
                    category=category,
                    proficiency=best_prof,
                    years_used=max(prev.years_used, skill.years_used),
                    verified=prev.verified or skill.verified,
                )
        return list(merged.values())
