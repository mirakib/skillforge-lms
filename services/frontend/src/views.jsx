import React, { useState } from 'react';
import { ArrowLeft, ArrowRight, Check, Search } from 'lucide-react';
import { CourseCard, CourseIcon, ErrorMessage, LessonCount, LoadState, Progress, Select, categories, levels, useLoad } from './ui';

function Heading({ title, children, action }) {
  return <header className="page-heading">
    <div><h1>{title}</h1>{children && <p>{children}</p>}</div>
    {action}
  </header>;
}

export function Catalog({ request }) {
  const courses = useLoad(signal => request('courses/catalog', { signal }), [request]);
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('All categories');

  return <>
    <section className="hero"><div><h1>Course catalog</h1><p>Explore free, self-paced courses and build skills at your own pace.</p></div></section>
    <section aria-labelledby="catalog-heading">
      <div className="section-bar">
        <h2 id="catalog-heading">Explore courses</h2>
        <div className="filters">
          <label className="sr-only" htmlFor="course-search">Search courses</label>
          <div className="search-field">
            <Search size={16} aria-hidden="true" />
            <input id="course-search" type="search" placeholder="Search courses" value={search} onChange={event => setSearch(event.target.value)} />
          </div>
          <label className="sr-only" htmlFor="course-category">Category</label>
          <Select id="course-category" value={category} onChange={event => setCategory(event.target.value)}>
            {['All categories', ...categories].map(option => <option key={option}>{option}</option>)}
          </Select>
        </div>
      </div>
      <LoadState state={courses}>{all => {
        const matches = all.filter(course => (category === 'All categories' || course.category === category) &&
          `${course.title} ${course.description}`.toLowerCase().includes(search.trim().toLowerCase()));
        if (!matches.length) return <p className="panel state">{all.length ? 'No courses match your filters.' : 'No courses have been published yet.'}</p>;
        return <div className="course-grid">{matches.map(course => <CourseCard key={course.id} course={course} />)}</div>;
      }}</LoadState>
    </section>
  </>;
}

export function CourseDetails({ request, id, user }) {
  const state = useLoad(async signal => {
    const course = await request(`courses/${id}`, { signal });
    const enrollments = user?.role === 'student' ? await request('enrollments', { signal }) : [];
    return { course, enrollment: enrollments.find(item => item.course_id === id) };
  }, [request, id, user?.role]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  async function enroll() {
    setBusy(true);
    setError('');
    try {
      const enrollment = await request('enrollments', { method: 'POST', body: { course_id: id } });
      window.location.hash = `/learning/${enrollment.id}`;
    } catch (failure) { setError(failure.message); }
    finally { setBusy(false); }
  }

  return <>
    <a className="back-link" href="#/catalog"><ArrowLeft size={16} aria-hidden="true" />Course catalog</a>
    <LoadState state={state}>{({ course, enrollment }) => <div className="detail-grid">
      <section className="panel detail-main">
        <CourseIcon category={course.category} />
        <p className="category">{course.category}</p><h1>{course.title}</h1>
        <p className="preserve-lines">{course.description}</p>
        <h2>Syllabus</h2>
        <ol className="lesson-list">{course.lessons.map((lesson, index) => <li key={lesson.id}>
          <span className="lesson-number">{index + 1}</span>{lesson.title}
        </li>)}</ol>
      </section>
      <aside className="panel detail-aside">
        <h2>Course details</h2>
        <dl><div><dt>Level</dt><dd>{course.level}</dd></div>
          <div><dt>Format</dt><dd>Self-paced</dd></div><div><dt>Lessons</dt><dd>{course.lesson_count}</dd></div>
          <div><dt>Price</dt><dd>Free</dd></div></dl>
        <ErrorMessage error={error} />
        {enrollment ? <a className="button primary" href={`#/learning/${enrollment.id}`}>Open course</a>
          : user?.role === 'student' ? <button className="button primary" disabled={busy} onClick={enroll}>{busy ? 'Enrolling…' : 'Enroll for free'}</button>
          : !user ? <a className="button primary" href="#/login">Sign in to enroll</a> : null}
      </aside>
    </div>}</LoadState>
  </>;
}

export function Dashboard({ request, user }) {
  const state = useLoad(signal => request('enrollments', { signal }), [request]);
  return <>
    <Heading title="My learning" action={<a className="button primary" href="#/catalog">Browse catalog</a>}>Welcome, {user.name.split(' ')[0]}.</Heading>
    <LoadState state={state}>{items => {
      const completed = items.filter(item => item.completed_at).length;
      return <>
        <div className="stats">
          <div className="panel"><span>Enrolled courses</span><strong>{items.length}</strong></div>
          <div className="panel"><span>In progress</span><strong>{items.length - completed}</strong></div>
          <div className="panel"><span>Completed</span><strong>{completed}</strong></div>
        </div>
        <h2 className="section-title">Your courses</h2>
        {items.length ? <div className="panel records">{items.map(item => <article key={item.id} className="record">
          <div><h3>{item.course_title}</h3><p>{item.completed_lesson_ids.length} of {item.lesson_ids.length} lessons complete</p></div>
          <Progress value={item.progress} />
          <a className="button" href={`#/learning/${item.id}`}>{item.completed_at ? 'Review course' : 'Continue learning'}</a>
        </article>)}</div> : <div className="panel state"><h3>No courses yet</h3><p>Enroll in a course from the catalog to get started.</p></div>}
      </>;
    }}</LoadState>
  </>;
}

export function Learning({ request, id }) {
  const state = useLoad(signal => request(`enrollments/${id}/learn`, { signal }), [request, id]);
  return <>
    <a className="back-link" href="#/dashboard"><ArrowLeft size={16} aria-hidden="true" />My learning</a>
    <LoadState state={state}>{data => <LessonReader request={request} data={data} />}</LoadState>
  </>;
}

function LessonReader({ request, data }) {
  const { course } = data;
  const [enrollment, setEnrollment] = useState(data.enrollment);
  const [selected, setSelected] = useState(() => {
    const next = course.lessons.findIndex(lesson => !enrollment.completed_lesson_ids.includes(lesson.id));
    return next < 0 ? 0 : next;
  });
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const lesson = course.lessons[selected];
  const done = enrollment.completed_lesson_ids.includes(lesson.id);

  async function complete() {
    setError('');
    setBusy(true);
    try {
      setEnrollment(await request(`enrollments/${enrollment.id}/lessons/${lesson.id}`, { method: 'PUT' }));
    } catch (failure) { setError(failure.message); }
    finally { setBusy(false); }
  }

  return <>
    <Heading title={course.title}>{enrollment.completed_at ? 'Course completed' : 'Course in progress'}</Heading>
    <div className="learning-grid">
      <aside className="panel syllabus"><h2>Course content</h2><Progress value={enrollment.progress} />
        <ol>{course.lessons.map((item, index) => {
          const completed = enrollment.completed_lesson_ids.includes(item.id);
          return <li key={item.id}>
            <button className={index === selected ? 'selected' : ''} aria-current={index === selected ? 'step' : undefined}
              onClick={() => { setSelected(index); setError(''); }} disabled={busy}>
              <span className="lesson-number">{completed ? <Check size={16} aria-hidden="true" /> : index + 1}</span>
              <span>{item.title}{completed && <span className="sr-only">, completed</span>}</span>
            </button>
          </li>;
        })}</ol>
      </aside>
      <article className="panel lesson-content">
        <p className="category">Lesson {selected + 1} of {course.lessons.length}</p>
        <h2>{lesson.title}</h2>
        <p className="preserve-lines">{lesson.content}</p>
        {lesson.video_url && <a className="inline-link" href={lesson.video_url} target="_blank" rel="noreferrer">Open lesson video</a>}
        <ErrorMessage error={error} />
        <footer className="actions">
          {done ? <span className="badge success" role="status">Completed</span>
            : <button className="button primary" onClick={complete} disabled={busy}>{busy ? 'Saving…' : 'Mark lesson complete'}</button>}
          {selected + 1 < course.lessons.length && <button className="button" disabled={busy} onClick={() => { setSelected(selected + 1); setError(''); }}>
            Next lesson <ArrowRight size={16} aria-hidden="true" />
          </button>}
        </footer>
      </article>
    </div>
  </>;
}

export function Studio({ request, user }) {
  const state = useLoad(signal => request('courses/mine', { signal }), [request]);
  return <>
    <Heading title="Instructor studio" action={<a className="button primary" href="#/editor/new">Create course</a>}>Welcome, {user.name.split(' ')[0]}. Manage courses, lessons, and enrollments.</Heading>
    <LoadState state={state}>{courses => courses.length ? <div className="panel records">
      {courses.map(course => <article className="record" key={course.id}>
        <div><h3>{course.title}</h3><p>{course.category} <span aria-hidden="true">·</span> <LessonCount count={course.lesson_count} /></p></div>
        <span className={course.published ? 'badge success' : 'badge'}>{course.published ? 'Published' : 'Draft'}</span>
        <a className="button" href={`#/editor/${course.id}`}>Manage course</a>
      </article>)}
    </div> : <div className="panel state"><h2>No courses yet</h2><p>Create a course to start adding lessons.</p></div>}</LoadState>
  </>;
}

export function CourseEditor({ request, id }) {
  const isNew = id === 'new';
  const state = useLoad(signal => isNew ? Promise.resolve(null) : request(`courses/${id}/manage`, { signal }), [request, id, isNew]);
  return <>
    <a className="back-link" href="#/studio"><ArrowLeft size={16} aria-hidden="true" />Instructor studio</a>
    <LoadState state={state}>{course => <Editor request={request} initialCourse={course} />}</LoadState>
  </>;
}

function Editor({ request, initialCourse }) {
  const [course, setCourse] = useState(initialCourse);
  const [tab, setTab] = useState('details');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [lesson, setLesson] = useState(null);
  const [remove, setRemove] = useState(null);
  const base = `courses/${course?.id}`;

  async function write(path, options, feedback) {
    setBusy(true);
    setError('');
    setMessage('');
    try {
      const updated = await request(path, options);
      setCourse(updated);
      setMessage(feedback);
      return updated;
    } catch (failure) { setError(failure.message); return null; }
    finally { setBusy(false); }
  }

  async function saveCourse(event) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.currentTarget));
    const updated = await write(course ? base : 'courses', { method: course ? 'PUT' : 'POST', body }, 'Course details saved.');
    if (!initialCourse && updated) window.location.hash = `/editor/${updated.id}`;
  }

  async function saveLesson(event) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.currentTarget));
    body.video_url = body.video_url || null;
    const updated = await write(
      lesson.id ? `${base}/lessons/${lesson.id}` : `${base}/lessons`,
      { method: lesson.id ? 'PUT' : 'POST', body },
      'Lesson saved.',
    );
    if (updated) setLesson(null);
  }

  function selectTab(value) {
    setTab(value);
    setError('');
    setMessage('');
    setRemove(null);
  }

  return <>
    <Heading title={course ? course.title : 'Create course'} action={course && <div className="actions">
      <span className={course.published ? 'badge success' : 'badge'}>{course.published ? 'Published' : 'Draft'}</span>
      {course.published ? <a className="button" href={`#/course/${course.id}`}>View in catalog</a>
        : <button className="button primary" disabled={busy || !course.lessons.length}
          onClick={() => write(`${base}/publish`, { method: 'POST' }, 'Course published.')}>Publish course</button>}
    </div>} />
    {course && <div className="tabs" role="group" aria-label="Course management sections">
      {['details', 'lessons', 'students'].map(value => <button key={value} type="button"
        aria-pressed={value === tab} className={value === tab ? 'active' : ''} disabled={busy}
        onClick={() => selectTab(value)}>{value}</button>)}
    </div>}
    <ErrorMessage error={error} />
    {message && <p className="feedback" role="status">{message}</p>}
    {tab === 'details' && <form onSubmit={saveCourse} className="panel editor-form">
      <h2>Course details</h2>
      <label>Title<input name="title" defaultValue={course?.title} required minLength={3} maxLength={120} /></label>
      <label>Description<textarea name="description" defaultValue={course?.description} required minLength={12} maxLength={3000} rows={4} /></label>
      <div className="form-pair">
        <label>Category<Select name="category" defaultValue={course?.category}>{categories.map(value => <option key={value}>{value}</option>)}</Select></label>
        <label>Level<Select name="level" defaultValue={course?.level}>{levels.map(value => <option key={value}>{value}</option>)}</Select></label>
      </div>
      <button className="button primary" disabled={busy}>{busy ? 'Saving…' : course ? 'Save changes' : 'Create draft'}</button>
      {course && !course.published && !course.lessons.length && <p className="muted">Add a lesson before publishing.</p>}
    </form>}
    {tab === 'lessons' && <section className="panel editor-form">
      <div className="section-bar"><h2>Lessons</h2>
        {!course.published && <button className="button primary" onClick={() => { setLesson({}); setRemove(null); }} disabled={busy}>Add lesson</button>}
      </div>
      {course.published && <p className="muted">The published syllabus is fixed. You can edit existing lesson content.</p>}
      {!course.lessons.length && !lesson && <p>No lessons have been added.</p>}
      <ol className="lesson-list">{course.lessons.map((item, index) => <li key={item.id}>
        <span className="lesson-number">{index + 1}</span><strong>{item.title}</strong>
        <div className="actions">
          <button className="button" disabled={busy} onClick={() => { setLesson(item); setRemove(null); }}>Edit</button>
          {!course.published && <button className="button" disabled={busy} onClick={() => { setRemove(item); setLesson(null); }}>Remove</button>}
        </div>
      </li>)}</ol>
      {remove && <div className="confirm"><p>Remove “{remove.title}”?</p><div className="actions">
        <button className="button danger" disabled={busy} onClick={async () => {
          if (await write(`${base}/lessons/${remove.id}`, { method: 'DELETE' }, 'Lesson removed.')) setRemove(null);
        }}>Remove lesson</button>
        <button className="button" disabled={busy} onClick={() => setRemove(null)}>Cancel</button>
      </div></div>}
      {lesson && <form className="lesson-form" key={lesson.id || 'new-lesson'} onSubmit={saveLesson}>
        <h3>{lesson.id ? 'Edit lesson' : 'New lesson'}</h3>
        <label>Title<input name="title" defaultValue={lesson.title} required minLength={3} maxLength={120} /></label>
        <label>Lesson content<textarea name="content" defaultValue={lesson.content} required rows={7} maxLength={20000} /></label>
        <label>External video URL <span className="muted">(optional)</span><input name="video_url" type="url" defaultValue={lesson.video_url || ''} placeholder="https://" /></label>
        <div className="actions"><button className="button primary" disabled={busy}>{busy ? 'Saving…' : 'Save lesson'}</button>
          <button type="button" className="button" disabled={busy} onClick={() => setLesson(null)}>Cancel</button></div>
      </form>}
    </section>}
    {tab === 'students' && <Roster request={request} id={course.id} />}
  </>;
}

function Roster({ request, id }) {
  const state = useLoad(signal => request(`enrollments/roster/${id}`, { signal }), [request, id]);
  return <section className="panel editor-form"><h2>Enrolled students</h2>
    <LoadState state={state}>{students => students.length ? <div className="table-wrap"><table>
      <thead><tr><th scope="col">Student</th><th scope="col">Enrolled</th><th scope="col">Progress</th></tr></thead>
      <tbody>{students.map(item => <tr key={item.student_id}><td>{item.student_name}</td>
        <td>{new Date(item.created_at).toLocaleDateString()}</td><td><Progress value={item.progress} /></td></tr>)}</tbody>
    </table></div> : <p>No students have enrolled in this course.</p>}</LoadState>
  </section>;
}
