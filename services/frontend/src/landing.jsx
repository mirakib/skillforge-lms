import React from 'react';
import { ArrowRight } from 'lucide-react';
import studyDesk from './assets/study-desk.jpg';
import { Brand, CourseCard, LoadState, SkipLink, useLoad } from './ui';

export default function Landing({ request, user, dashboard }) {
  const courses = useLoad(signal => request('courses/catalog', { signal }), [request]);
  const accountLabel = user?.role === 'instructor' ? 'Instructor studio' : 'My learning';

  return <div className="landing">
    <SkipLink />
    <header className="landing-header">
      <div className="landing-width landing-header-inner">
        <Brand />
        <nav aria-label="Main navigation">
          <a href="#/catalog">Course catalog</a>
          {user
            ? <a className="button primary" href={`#${dashboard}`}>{accountLabel}</a>
            : <><a href="#/login">Sign in</a><a className="button primary" href="#/register">Create account</a></>}
        </nav>
      </div>
    </header>

    <main id="main-content" tabIndex={-1}>
      <section className="landing-hero">
        <div className="landing-width landing-hero-inner">
          <div className="landing-intro">
            <p className="landing-kicker">Free, self-paced courses</p>
            <h1>Build skills that move you forward.</h1>
            <p className="landing-summary">Explore technology, design, business, and data. Work through practical lessons and pick up where you left off.</p>
            <div className="landing-actions">
              <a className="button primary" href="#/catalog">Explore courses <ArrowRight size={18} aria-hidden="true" /></a>
              <a className="button" href={user ? `#${dashboard}` : '#/register'}>{user ? 'Open workspace' : 'Create a free account'}</a>
            </div>
          </div>
          <img className="landing-photo" src={studyDesk} alt="" width="1448" height="1086" fetchPriority="high" />
        </div>
      </section>

      <section className="landing-width landing-courses" aria-labelledby="featured-courses">
        <div className="landing-section-header">
          <div><h2 id="featured-courses">Find your next course</h2><p>Start with a recently published course.</p></div>
          <a className="button" href="#/catalog">View full catalog</a>
        </div>
        <LoadState state={courses}>{all => all.length
          ? <div className="landing-course-grid">{all.slice(0, 3).map(course =>
              <CourseCard key={course.id} course={course} />)}</div>
          : <p className="panel state">Courses will appear here when instructors publish them.</p>}
        </LoadState>
      </section>

      {user?.role !== 'student' && <section className="landing-width">
        <div className="landing-teaching">
          <div><h2>Teach what you know.</h2><p>Publish courses, manage lessons, and follow your students’ progress from the instructor studio.</p></div>
          <a className="button" href={user ? '#/studio' : '#/login'}>{user ? 'Open instructor studio' : 'Instructor sign in'}</a>
        </div>
      </section>}
    </main>

    <footer className="landing-footer">
      <div className="landing-width"><Brand /><a href="#/catalog">Course catalog</a></div>
    </footer>
  </div>;
}
