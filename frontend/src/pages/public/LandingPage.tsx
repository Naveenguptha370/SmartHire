import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Search,
  Sparkles,
  FileSearch,
  ShieldCheck,
  BarChart3,
  ArrowRight,
  CheckCircle2,
  Briefcase,
  Users,
  Zap,
} from 'lucide-react';
import { PublicLayout } from '../../components/layout/PublicLayout';
import { Button, Card } from '../../components/ui';
import { JobCard } from '../../components/shared/JobCard';
import { jobApi } from '../../api/job.api';
import { Job } from '../../types';

export const LandingPage: React.FC = () => {
  const navigate = useNavigate();
  const [search, setSearch] = useState('');
  const [featuredJobs, setFeaturedJobs] = useState<Job[]>([]);

  useEffect(() => {
    jobApi
      .listPublic({ limit: 3, sortBy: 'newest' })
      .then((res) => setFeaturedJobs(res.data.data.jobs))
      .catch(() => {});
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    navigate(search.trim() ? `/jobs?search=${encodeURIComponent(search.trim())}` : '/jobs');
  };

  return (
    <PublicLayout>
      {/* Hero */}
      <section className="relative overflow-hidden bg-gradient-to-b from-slate-900 via-slate-900 to-indigo-950 text-white">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_right,rgba(99,102,241,0.28),transparent_45%)]" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 lg:py-28 text-center">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-indigo-500/15 border border-indigo-400/30 text-indigo-200 text-xs font-semibold mb-6">
            <Sparkles className="w-3.5 h-3.5" />
            AI-Powered Resume Parsing & Transparent Skill Matching
          </div>
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight max-w-4xl mx-auto leading-tight">
            Find your next role with{' '}
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-300 to-sky-300">
              precision matching
            </span>
          </h1>
          <p className="mt-6 text-base sm:text-lg text-slate-300 max-w-2xl mx-auto">
            SmartHire connects candidates, recruiters, and administrators on a unified platform with automated resume extraction, real-time compatibility scores, and streamlined interview workflows.
          </p>

          <form
            onSubmit={handleSearch}
            className="mt-10 max-w-2xl mx-auto bg-white rounded-2xl p-2 shadow-2xl flex flex-col sm:flex-row gap-2"
          >
            <div className="flex-1 flex items-center gap-2.5 px-3">
              <Search className="w-5 h-5 text-slate-400 shrink-0" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search job titles, skills (e.g. React, Python, Docker)..."
                className="w-full py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:outline-none"
              />
            </div>
            <Button type="submit" size="lg" className="sm:w-auto w-full">
              Search Jobs
            </Button>
          </form>

          <div className="mt-8 flex flex-wrap items-center justify-center gap-6 text-xs text-slate-300">
            <span className="inline-flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" /> Local deterministic AI fallback
            </span>
            <span className="inline-flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" /> PDF & DOCX resume parsing
            </span>
            <span className="inline-flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" /> Role-based dashboards
            </span>
          </div>
        </div>
      </section>

      {/* Stats Strip */}
      <section className="bg-white border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 grid grid-cols-2 md:grid-cols-4 gap-6 text-center">
          {[
            { icon: <Briefcase className="w-5 h-5 text-indigo-600 mx-auto mb-1" />, val: '100%', label: 'Real SQLite Persistence' },
            { icon: <Zap className="w-5 h-5 text-indigo-600 mx-auto mb-1" />, val: '60+ Skills', label: 'Automated Extraction Catalog' },
            { icon: <Users className="w-5 h-5 text-indigo-600 mx-auto mb-1" />, val: '3 Portals', label: 'Candidate, Recruiter & Admin' },
            { icon: <ShieldCheck className="w-5 h-5 text-indigo-600 mx-auto mb-1" />, val: 'JWT + RBAC', label: 'Secured REST API' },
          ].map((item) => (
            <div key={item.label}>
              {item.icon}
              <p className="text-xl font-bold text-slate-900">{item.val}</p>
              <p className="text-xs text-slate-500">{item.label}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section id="features" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center max-w-2xl mx-auto mb-14">
          <h2 className="text-3xl font-extrabold text-slate-900">Built for modern hiring teams</h2>
          <p className="mt-3 text-slate-600">
            Transparent compatibility scoring, structured application pipelines, and actionable analytics in one cohesive SaaS platform.
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-6">
          {[
            {
              icon: <FileSearch className="w-6 h-6 text-indigo-600" />,
              title: 'Resume Parsing & Skill Extraction',
              desc: 'Upload PDF, DOCX, or TXT resumes to automatically extract structured text, detect technical and soft skills, and boost your profile.',
            },
            {
              icon: <Sparkles className="w-6 h-6 text-indigo-600" />,
              title: 'Transparent Match Scoring',
              desc: 'Every candidate sees a weighted breakdown across skills (55%), experience (25%), and keywords (20%) with missing skill recommendations.',
            },
            {
              icon: <BarChart3 className="w-6 h-6 text-indigo-600" />,
              title: 'Recruiter & Admin Analytics',
              desc: 'Interactive Recharts dashboards track job performance, applicant funnel conversions, interviews, and platform moderation activity.',
            },
          ].map((f) => (
            <Card key={f.title} className="p-6 hover:shadow-md transition-shadow">
              <div className="w-12 h-12 rounded-xl bg-indigo-50 flex items-center justify-center mb-4">
                {f.icon}
              </div>
              <h3 className="text-lg font-bold text-slate-900">{f.title}</h3>
              <p className="mt-2 text-sm text-slate-600 leading-relaxed">{f.desc}</p>
            </Card>
          ))}
        </div>
      </section>

      {/* Featured Jobs */}
      <section className="bg-slate-100/70 border-y border-slate-200 py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-10">
            <div>
              <h2 className="text-3xl font-extrabold text-slate-900">Latest opportunities</h2>
              <p className="mt-2 text-slate-600">Explore live positions pulled directly from the SmartHire database.</p>
            </div>
            <Link to="/jobs">
              <Button variant="outline" icon={<ArrowRight className="w-4 h-4" />}>
                View All Jobs
              </Button>
            </Link>
          </div>

          <div className="grid md:grid-cols-3 gap-6">
            {featuredJobs.map((job) => (
              <JobCard key={job.id} job={job} />
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center max-w-2xl mx-auto mb-14">
          <h2 className="text-3xl font-extrabold text-slate-900">How SmartHire works</h2>
        </div>
        <div className="grid md:grid-cols-3 gap-8">
          {[
            { step: '01', title: 'Create your account', desc: 'Sign up as a Candidate to apply and match, or as a Recruiter to publish roles and review applicants.' },
            { step: '02', title: 'Upload resume or post jobs', desc: 'Candidates upload resumes for automatic skill extraction; recruiters define requirements and required skills.' },
            { step: '03', title: 'Match, shortlist & interview', desc: 'Track transparent match scores, manage application statuses, and schedule online or offline interviews.' },
          ].map((s) => (
            <div key={s.step} className="relative">
              <span className="text-5xl font-black text-indigo-100">{s.step}</span>
              <h3 className="mt-2 text-lg font-bold text-slate-900">{s.title}</h3>
              <p className="mt-2 text-sm text-slate-600">{s.desc}</p>
            </div>
          ))}
        </div>

        <div className="mt-16 rounded-3xl bg-gradient-to-r from-indigo-600 to-slate-900 p-8 sm:p-12 text-center text-white">
          <h3 className="text-2xl sm:text-3xl font-extrabold">Ready to launch your career or hire top talent?</h3>
          <p className="mt-3 text-indigo-100 max-w-xl mx-auto text-sm sm:text-base">
            Create an account in seconds or explore the portal with pre-seeded demo credentials on the login page.
          </p>
          <div className="mt-7 flex flex-wrap justify-center gap-3">
            <Link to="/register">
              <Button size="lg" variant="secondary" className="bg-white text-slate-900 hover:bg-slate-100">
                Create Free Account
              </Button>
            </Link>
            <Link to="/login">
              <Button size="lg" variant="outline" className="border-white/30 bg-transparent text-white hover:bg-white/10">
                Sign In to Demo
              </Button>
            </Link>
          </div>
        </div>
      </section>
    </PublicLayout>
  );
};
