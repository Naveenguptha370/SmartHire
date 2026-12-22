# Authentication & Authorization

SmartHire implements stateless JWT Bearer authentication with bcryptjs password hashing (10 salt rounds).

- **Roles:** `CANDIDATE`, `RECRUITER`, `ADMIN`
- **Middleware:** `authenticate`, `optionalAuthenticate`, and `authorize(...roles)`
- **Ownership Checks:** Recruiters may only modify/delete their own job postings and manage applicants/interviews for their own jobs. Candidates may only manage their own resumes, saved jobs, and applications.
- **Data Safety:** `sanitizeUser` strips `passwordHash` from every API response.
