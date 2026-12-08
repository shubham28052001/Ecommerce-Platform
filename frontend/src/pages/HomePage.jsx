import { Link } from 'react-router-dom'
import heroImage from '../assets/hero.png'
import { useAuth } from '../context/AuthContext.jsx'

function HomePage() {
  const { user } = useAuth()

  return (
    <main className="mx-auto grid min-h-[calc(100vh-4rem)] max-w-7xl items-center gap-10 px-5 py-12 sm:px-8 lg:grid-cols-2">
      <section className="max-w-xl">
        <p className="mb-4 text-sm font-semibold uppercase tracking-[0.2em] text-blue-600">
          Welcome to ShopSphere
        </p>
        <h1 className="text-4xl font-bold leading-tight tracking-tight text-slate-900 sm:text-6xl">
          Find something you&apos;ll love.
        </h1>
        <p className="mt-5 max-w-lg text-lg leading-8 text-slate-600">
          Explore our collection and enjoy a simple, secure shopping experience.
        </p>
        {!user && (
          <Link
            to="/login"
            className="mt-8 inline-flex rounded-lg bg-blue-600 px-6 py-3 font-semibold text-white shadow-sm transition hover:bg-blue-700"
          >
            Login to get started
          </Link>
        )}
      </section>

      <div className="overflow-hidden rounded-3xl bg-slate-100">
        <img
          src={heroImage}
          alt="Featured products"
          className="h-full max-h-[34rem] w-full object-cover"
        />
      </div>
    </main>
  )
}

export default HomePage
