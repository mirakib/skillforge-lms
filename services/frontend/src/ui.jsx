import React, { useEffect, useState } from 'react';
import { ArrowUpRight, BookOpen, BookOpenText, BriefcaseBusiness, ChartNoAxesColumnIncreasing, CodeXml, PenTool } from 'lucide-react';

export const categories = ['Technology', 'Design', 'Business', 'Data'];
export const levels = ['Beginner', 'Intermediate', 'Advanced'];

export function Brand() {
  return <a className="brand" href="#/"><span className="brand-mark" aria-hidden="true"><BookOpen size={20} /></span>LearnHub</a>;
}

export function SkipLink() {
  return <a className="skip" href="#main-content" onClick={event => {
    event.preventDefault();
    document.getElementById('main-content').focus();
  }}>Skip to content</a>;
}

export function initials(name) {
  return name.split(/\s+/).slice(0, 2).map(word => word[0]).join('').toUpperCase();
}

export function ErrorMessage({ error }) {
  return error ? <p className="error" role="alert">{error}</p> : null;
}

export function Loading() {
  return <p className="loading" role="status">Loading…</p>;
}

export function Select({ children, ...props }) {
  return <span className="select-wrap"><select {...props}>{children}</select></span>;
}

export function useLoad(load, dependencies) {
  const [state, setState] = useState({ data: null, error: '', loading: true });
  const [version, setVersion] = useState(0);
  useEffect(() => {
    const abort = new AbortController();
    setState({ data: null, error: '', loading: true });
    load(abort.signal).then(data => {
      if (!abort.signal.aborted) setState({ data, error: '', loading: false });
    }).catch(error => {
      if (!abort.signal.aborted) setState({ data: null, error: error.message, loading: false });
    });
    return () => abort.abort();
  }, [...dependencies, version]);
  return { ...state, retry: () => setVersion(previous => previous + 1) };
}

export function LoadState({ state, children }) {
  if (state.loading) return <Loading />;
  if (state.error) return <section className="panel state"><ErrorMessage error={state.error} />
    <button className="button" onClick={state.retry}>Try again</button></section>;
  return children(state.data);
}

const courseIcons = { Technology: CodeXml, Design: PenTool, Business: BriefcaseBusiness, Data: ChartNoAxesColumnIncreasing };

export function CourseIcon({ category }) {
  const Icon = courseIcons[category];
  return <span className={`course-icon ${category.toLowerCase()}`} aria-hidden="true"><Icon strokeWidth={1.8} /></span>;
}

export function LessonCount({ count }) {
  return <span className="lesson-count"><BookOpenText size={15} aria-hidden="true" />{count} {count === 1 ? 'lesson' : 'lessons'}</span>;
}

export function CourseCard({ course }) {
  return <article className="panel course-card">
    <div className={`course-cover ${course.category.toLowerCase()}`}><CourseIcon category={course.category} /></div>
    <div className="course-card-body">
      <p className="category">{course.category}</p>
      <h3><a href={`#/course/${course.id}`}>{course.title}</a></h3>
      <p className="course-description">{course.description}</p>
    </div>
    <footer>
      <LessonCount count={course.lesson_count} /><span>{course.level}</span>
      <ArrowUpRight className="course-arrow" size={17} aria-hidden="true" />
    </footer>
  </article>;
}

export function Progress({ value }) {
  return <div className="progress">
    <progress max="100" value={value} aria-label="Course progress" /><span>{value}%</span>
  </div>;
}
