import React, { useCallback, useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Bell, BookOpen, LayoutGrid, Presentation, SlidersHorizontal } from 'lucide-react';
import { api } from './api';
import Landing from './landing';
import { CourseDetails, Dashboard, Learning, Studio, CourseEditor, Catalog } from './views';
import { Brand, ErrorMessage, Loading, SkipLink, initials } from './ui';
import '@fontsource-variable/dm-sans';
import '@fontsource/instrument-serif/latin-400.css';
import './style.css';
import './landing.css';

function readSession() {
  try { return JSON.parse(sessionStorage.getItem('learnhub-session')); }
  catch { return null; }
}

function useRoute() {
  const current = () => window.location.hash.slice(1) || '/';
  const [path, setPath] = useState(current);
  useEffect(() => {
    const update = () => { setPath(current()); window.scrollTo(0, 0); };
    window.addEventListener('hashchange', update);
    return () => window.removeEventListener('hashchange', update);
  }, []);
  return path.split('/').filter(Boolean);
}

function App() {
  const [page, id] = useRoute();
  const [session, setSession] = useState(readSession);
  const [notices, setNotices] = useState({ items: [], unread: 0 });
  const [noticeError, setNoticeError] = useState('');
  const [open, setOpen] = useState(false);
  const user = session?.user;
  const token = session?.token;
  const noticePanel = useRef(null);

  function saveSession(value) {
    if (value) sessionStorage.setItem('learnhub-session', JSON.stringify(value));
    else sessionStorage.removeItem('learnhub-session');
    setSession(value);
  }

  function signOut() {
    saveSession(null);
    setNotices({ items: [], unread: 0 });
    setOpen(false);
    window.location.hash = '/catalog';
  }

  const request = useCallback(async (path, options) => {
    try {
      return await api(path, token, options);
    } catch (error) {
      if (error.status === 401 && token) {
        sessionStorage.removeItem('learnhub-session');
        setSession(null);
        setNotices({ items: [], unread: 0 });
        setOpen(false);
        window.location.hash = '/login';
      }
      throw error;
    }
  }, [token]);

  const refreshNotices = useCallback(async (signal) => {
    try {
      const result = await request('notifications', { signal });
      if (!signal?.aborted) { setNotices(result); setNoticeError(''); }
    } catch (error) {
      if (error.name !== 'AbortError') setNoticeError(error.message);
    }
  }, [request]);

  useEffect(() => {
    if (!token) return;
    const abort = new AbortController();
    refreshNotices(abort.signal);
    const timer = setInterval(() => refreshNotices(abort.signal), 6000);
    return () => { abort.abort(); clearInterval(timer); };
  }, [token, refreshNotices]);

  useEffect(() => {
    if (!open) return;
    const closeOutside = event => {
      if (!noticePanel.current?.contains(event.target)) setOpen(false);
    };
    const closeOnEscape = event => {
      if (event.key === 'Escape') {
        setOpen(false);
        noticePanel.current?.querySelector('button')?.focus();
      }
    };
    document.addEventListener('pointerdown', closeOutside);
    document.addEventListener('keydown', closeOnEscape);
    return () => {
      document.removeEventListener('pointerdown', closeOutside);
      document.removeEventListener('keydown', closeOnEscape);
    };
  }, [open]);

  async function markRead(item) {
    try {
      await request(item ? `notifications/${item._id}/read` : 'notifications/read-all', { method: 'PATCH' });
      await refreshNotices();
    } catch (error) { setNoticeError(error.message); }
  }

  const studio = user?.role === 'instructor';
  const dashboard = studio ? '/studio' : '/dashboard';
  const authPage = page === 'login' || page === 'register';
  const active = ({ course: 'catalog', learning: 'dashboard', editor: 'studio', register: 'login' })[page] || page;
  const labels = {
    catalog: 'Course catalog', course: 'Course details', dashboard: 'My learning', learning: 'Lesson',
    studio: 'Instructor studio', editor: 'Course editor', profile: 'My profile', login: 'Sign in', register: 'Create account',
  };

  function signedIn(value) {
    saveSession(value);
    window.location.hash = value.user.role === 'instructor' ? '/studio' : '/dashboard';
  }

  if (!page) return <Landing request={request} user={user} dashboard={dashboard} />;

  let content;
  if (authPage) content = <Auth key={page} registering={page === 'register'} onSuccess={signedIn} user={user} />;
  else if (page === 'catalog') content = <Catalog request={request} />;
  else if (page === 'course' && id) content = <CourseDetails request={request} id={id} user={user} />;
  else if (!user && ['dashboard', 'learning', 'studio', 'editor', 'profile'].includes(page)) {
    content = <section className="panel state"><h1>Sign in to continue</h1><a className="button primary" href="#/login">Sign in</a></section>;
  } else if (page === 'dashboard' && user?.role === 'student') content = <Dashboard request={request} user={user} />;
  else if (page === 'learning' && id && user?.role === 'student') content = <Learning request={request} id={id} />;
  else if (page === 'studio' && studio) content = <Studio request={request} user={user} />;
  else if (page === 'editor' && id && studio) content = <CourseEditor request={request} id={id} />;
  else if (page === 'profile' && user) content = <Profile request={request} onSaved={value => saveSession({ token, user: value })} />;
  else content = <section className="panel state"><h1>Page unavailable</h1><a className="button primary" href="#/catalog">Browse catalog</a></section>;

  return <div className="app">
    <SkipLink />
    <aside className="sidebar">
      <Brand />
      <nav aria-label="Main navigation">
        <span className="nav-label">Workspace</span>
        {user && <Nav route={dashboard} active={active} icon={studio ? Presentation : BookOpen}>{studio ? 'Instructor studio' : 'My learning'}</Nav>}
        <Nav route="/catalog" active={active} icon={LayoutGrid}>Course catalog</Nav>
        {user && <Nav route="/profile" active={active} icon={SlidersHorizontal}>My profile</Nav>}
      </nav>
      {user && <div className="sidebar-account">
        <span className="avatar" aria-hidden="true">{initials(user.name)}</span>
        <div><strong>{user.name}</strong><span>{user.role}</span></div>
      </div>}
    </aside>
    <div className="workspace">
      <header className="topbar">
        <div className="breadcrumb"><span>Workspace</span><span aria-hidden="true">/</span><strong>{labels[page] || 'LearnHub'}</strong></div>
        <div className="top-actions">
          {user ? <>
            <div className="notice-wrap" ref={noticePanel}>
              <button aria-label={`Notifications, ${notices.unread} unread`} className="button icon-button" aria-expanded={open}
                onClick={() => { setOpen(!open); if (!open) refreshNotices(); }}>
                <Bell size={19} aria-hidden="true" />{notices.unread > 0 && <span className="unread-dot" />}
              </button>
              {open && <section className="notice-panel panel" aria-label="Notifications">
                <div className="notice-heading"><h2>Notifications</h2>{notices.unread > 0 && <button className="text-button" onClick={() => markRead()}>Mark all read</button>}</div>
                <ErrorMessage error={noticeError} />
                {!notices.items.length && !noticeError && <p className="notice-empty">You’re all caught up.</p>}
                <ul>{notices.items.map(item => <li key={item._id} className={item.readAt ? '' : 'unread'}>
                  <div><strong>{item.title}</strong><p>{item.message}</p><small>{new Date(item.createdAt).toLocaleString()}</small></div>
                  {!item.readAt && <button className="text-button" aria-label={`Mark ${item.title.toLowerCase()} as read`} onClick={() => markRead(item)}>Mark read</button>}
                </li>)}</ul>
              </section>}
            </div>
            <button className="button quiet" onClick={signOut}>Sign out</button>
          </> : <a className="button primary" href="#/login">Sign in</a>}
        </div>
      </header>
      <main id="main-content" tabIndex={-1} key={`${page}/${id || ''}`}>{content}</main>
    </div>
  </div>;
}

function Nav({ route, active, icon: Icon, children }) {
  const selected = active === route.slice(1);
  return <a href={`#${route}`} className={selected ? 'nav-link selected' : 'nav-link'} aria-current={selected ? 'page' : undefined}>
    <Icon size={18} strokeWidth={1.8} aria-hidden="true" />{children}
  </a>;
}

function Auth({ registering, onSuccess, user }) {
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.currentTarget));
    setBusy(true);
    setError('');
    try { onSuccess(await api(`users/${registering ? 'register' : 'login'}`, null, { method: 'POST', body })); }
    catch (failure) { setError(failure.message); }
    finally { setBusy(false); }
  }

  if (user) return <section className="panel state"><h1>Signed in as {user.name}</h1><a className="button primary" href={user.role === 'instructor' ? '#/studio' : '#/dashboard'}>Open workspace</a></section>;
  return <section className="auth panel">
    <h1>{registering ? 'Create an account' : 'Sign in to LearnHub'}</h1>
    <p>{registering ? 'Create a student account to enroll in courses.' : 'Access your courses and learning progress.'}</p>
    <form onSubmit={submit}>
      {registering && <label>Full name<input name="name" required minLength={2} maxLength={80} autoComplete="name" /></label>}
      <label>Email<input name="email" type="email" required autoComplete="username" /></label>
      <label>Password<input name="password" type="password" required minLength={10} maxLength={128} autoComplete={registering ? 'new-password' : 'current-password'} /></label>
      <ErrorMessage error={error} />
      <button className="button primary" disabled={busy}>{busy ? 'Please wait…' : registering ? 'Create account' : 'Sign in'}</button>
    </form>
    <p>{registering ? 'Already have an account? ' : 'New to LearnHub? '}<a className="inline-link" href={registering ? '#/login' : '#/register'}>{registering ? 'Sign in' : 'Create an account'}</a></p>
  </section>;
}

function Profile({ request, onSaved }) {
  const [profile, setProfile] = useState(null);
  const [error, setError] = useState('');
  const [saved, setSaved] = useState(false);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    const abort = new AbortController();
    request('users/me', { signal: abort.signal }).then(setProfile).catch(failure => {
      if (failure.name !== 'AbortError') setError(failure.message);
    });
    return () => abort.abort();
  }, [request]);

  async function update(event) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.currentTarget));
    setBusy(true);
    setSaved(false);
    setError('');
    try {
      const result = await request('users/me', { method: 'PATCH', body });
      setProfile(result);
      onSaved(result);
      setSaved(true);
    } catch (failure) { setError(failure.message); }
    finally { setBusy(false); }
  }

  return <section className="auth panel"><h1>My profile</h1><ErrorMessage error={error} />
    {profile ? <form onSubmit={update}>
      <label>Full name<input name="name" defaultValue={profile.name} minLength={2} maxLength={80} required /></label>
      <label>Email<input readOnly value={profile.email} /></label>
      <label>Role<input readOnly value={profile.role} /></label>
      <button className="button primary" disabled={busy}>{busy ? 'Saving…' : 'Save profile'}</button>
      {saved && <span role="status">Profile saved.</span>}
    </form> : !error && <Loading />}
  </section>;
}

createRoot(document.getElementById('root')).render(<App />);
