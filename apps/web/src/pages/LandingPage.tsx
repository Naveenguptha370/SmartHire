import { Link } from 'react-router-dom';
import {
  Sparkles,
  Search,
  FileCheck2,
  TrendingUp,
  ShieldCheck,
  ArrowRight,
  Briefcase,
  Users,
  CalendarCheck,
} from 'lucide-react';

export function LandingPage() {
  return (
    <div>
      {/* Hero */}
      <section className="relative overflow-hidden bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 text-white">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-20 sm:py-28">
          <div className="max-w-3xl">
            <span className="inline-flex items-center gap-2 rounded-full bg-indigo-500/20 px-3.5 py-1.5 text-xs font-semibold text-indigo-200 ring-1 ring-inset ring-indigo-400/30 mb-6">
              <Sparkles className="h-3.5 w-3.5" />
              Explainable AI Resume-to-Job Matching
            </span>
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight leading-tight">
              Hire smarter. Match faster. Land the role that fits you.
            </h1>
            <p className="mt-6 text-lg text-slate-300 leading-relaxed max-w-2xl">
              SmartHire connects ambitious candidates with top engineering teams using transparent
              skill extraction, compatibility scoring, end-to-end application tracking, and
              integrated interview scheduling.
            </p>
            <div className="mt-8 flex flex-wrap gap-4">
              <Link
                to="/jobs"
                className="inline-flex items-center gap-2 rounded-lg bg-indigo-500 px-6 py-3 text-sm font-semibold text-white shadow-lg hover:bg-indigo-400 transition"
              >
                <Search className="h-4 w-4" />
                Explore Open Roles
              </Link>
              <Link
                to="/register"
                className="inline-flex items-center gap-2 rounded-lg border border-slate-600 bg-white/5 px-6 py-3 text-sm font-semibold text-white hover:bg-white/10 transition"
              >
                Create Free Account
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          </div>

          <div className="mt-14 grid grid-cols-2 sm:grid-cols-4 gap-4 max-w-4xl">
            {[
              { label: 'Matching Engine', value: 'Transparent' },
              { label: 'Resume Parsing', value: 'PDF & DOCX' },
              { label: 'Role Portals', value: '3 Dashboards' },
              { label: 'Database', value: 'SQLite + Prisma' },
            ].map((stat) => (
              <div key={stat.label} className="rounded-xl border border-white/10 bg-white/5 p-4 backdrop-blur">
                <p className="text-lg font-bold text-white">{stat.value}</p>
                <p className="text-xs text-slate-300 mt-1">{stat.label}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center max-w-2xl mx-auto mb-14">
          <h2 className="text-3xl font-bold text-slate-900">Built for every stage of modern hiring</h2>
          <p className="mt-3 text-slate-600">
            Dedicated workflows for candidates, recruiters, and platform administrators — backed by real APIs and relational data.
          </p>
        </div>

        <div className="grid gap-6 md:grid-cols-3">
          {[
            {
              icon: FileCheck2,
              title: 'Resume Parsing & AI Match',
              desc: 'Upload PDF, DOCX, or TXT resumes to automatically extract skills, calculate job match percentages, and identify missing skills.',
            },
            {
              icon: Briefcase,
              title: 'Smart Job Discovery',
              desc: 'Search and filter roles by location, salary, experience, employment type, and skills with personalized relevance sorting.',
            },
            {
              icon: CalendarCheck,
              title: 'Pipeline & Interviews',
              desc: 'Track applications from submission to hire, schedule online or in-person interviews, and trigger real-time status notifications.',
            },
          ].map((f) => {
            const Icon = f.icon;
            return (
              <div key={f.title} className="card p-6 hover:shadow-md transition">
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600 mb-4">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="text-lg font-semibold text-slate-900">{f.title}</h3>
                <p className="mt-2 text-sm text-slate-600 leading-relaxed">{f.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Role Cards */}
      <section className="bg-white border-y border-slate-200 py-16">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 grid gap-6 md:grid-cols-3">
          <div className="rounded-xl bg-slate-50 border border-slate-200 p-6">
            <TrendingUp className="h-6 w-6 text-indigo-600 mb-3" />
            <h3 className="font-bold text-slate-900 text-lg">For Candidates</h3>
            <p className="text-sm text-slate-600 mt-2">
              Build your profile, upload resumes, get ranked job recommendations, save favorites, and track every interview.
            </p>
            <Link to="/register" className="inline-flex items-center gap-1 text-sm font-semibold text-indigo-600 mt-4 hover:underline">
              Join as Candidate <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
          <div className="rounded-xl bg-slate-50 border border-slate-200 p-6">
            <Users className="h-6 w-6 text-indigo-600 mb-3" />
            <h3 className="font-bold text-slate-900 text-lg">For Recruiters</h3>
            <p className="text-sm text-slate-600 mt-2">
              Manage your company profile, publish jobs, review applicants sorted by match score, shortlist talent, and view analytics.
            </p>
            <Link to="/register" className="inline-flex items-center gap-1 text-sm font-semibold text-indigo-600 mt-4 hover:underline">
              Post a Job <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
          <div className="rounded-xl bg-slate-50 border border-slate-200 p-6">
            <ShieldCheck className="h-6 w-6 text-indigo-600 mb-3" />
            <h3 className="font-bold text-slate-900 text-lg">For Administrators</h3>
            <p className="text-sm text-slate-600 mt-2">
              Monitor platform growth, manage users and suspensions, moderate job postings, and inspect security audit logs.
            </p>
            <Link to="/login" className="inline-flex items-center gap-1 text-sm font-semibold text-indigo-600 mt-4 hover:underline">
              Admin Sign In <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
