import React from 'react';
import { Link } from 'react-router-dom';
import { Button } from '../../components/ui';

export const NotFoundPage: React.FC = () => (
  <div className="min-h-screen flex flex-col items-center justify-center bg-slate-50 px-4 text-center">
    <p className="text-7xl font-black text-indigo-600">404</p>
    <h1 className="mt-4 text-2xl font-bold text-slate-900">Page not found</h1>
    <p className="mt-2 text-sm text-slate-600 max-w-md">
      The page you're looking for doesn't exist or may have been moved.
    </p>
    <div className="mt-6 flex gap-3">
      <Link to="/">
        <Button>Back Home</Button>
      </Link>
      <Link to="/jobs">
        <Button variant="outline">Browse Jobs</Button>
      </Link>
    </div>
  </div>
);
