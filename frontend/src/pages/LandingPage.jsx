import React, { useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Brain, Search, TrendingUp, Users, Zap } from 'lucide-react';
import gsap from 'gsap';
import TestimonialCarousel from '../components/TestimonialCarousel';

const pageVariants = {
  initial: { opacity: 0 },
  in: { opacity: 1 },
  out: { opacity: 0 },
};

const pageTransition = {
  type: 'tween',
  ease: 'anticipate',
  duration: 0.5,
};

const LandingPage = () => {
  const heroRef = useRef(null);

  useEffect(() => {
    const heroElements = heroRef.current;
    const q = gsap.utils.selector(heroElements);

    gsap.context(() => {
      const tl = gsap.timeline({ defaults: { ease: 'power3.out' } });
      tl.from(q('.hero-title-word'), {
        y: 50,
        opacity: 0,
        stagger: 0.1,
        duration: 0.8,
      })
      .from(q('.hero-subtitle'), { y: 20, opacity: 0, duration: 0.6 }, '-=0.4')
      .from(q('.hero-buttons'), { y: 20, opacity: 0, duration: 0.6 }, '-=0.4');
    }, heroRef);

  }, []);

  const features = [
    {
      icon: Brain,
      title: 'AI Resume Analysis',
      description: 'Get intelligent feedback on your resume with AI-powered insights and improvement suggestions.'
    },
    {
      icon: Search,
      title: 'Smart Job Matching',
      description: 'Our AI algorithm matches you with jobs that perfectly align with your skills and career goals.'
    },
    {
      icon: TrendingUp,
      title: 'Career Counseling',
      description: 'Receive personalized career guidance based on your strengths, interests, and market trends.'
    },
    {
      icon: Users,
      title: 'Employer Tools',
      description: 'Advanced screening tools for employers to find the perfect candidates efficiently.'
    }
  ];
  
  const titleWords = "Find Your Perfect Career with AI".split(" ");

  return (
    <motion.div
      initial="initial"
      animate="in"
      exit="out"
      variants={pageVariants}
      transition={pageTransition}
    >
      {/* Hero Section */}
      <section className="relative text-white overflow-hidden">
        {/* Background gradient */}
        <div className="absolute inset-0 bg-gradient-to-br from-blue-600 via-blue-700 to-indigo-800" aria-hidden="true" />
        {/* Subtle radial highlight (slightly lighter to increase text contrast) */}
        <div className="absolute inset-0 opacity-25 mix-blend-overlay bg-[radial-gradient(circle_at_50%_40%,rgba(255,255,255,0.45),transparent_60%)]" aria-hidden="true" />
        {/* Dark overlay to improve contrast (reduced opacity for better readability) */}
        <div className="absolute inset-0 bg-[rgba(10,24,68,0.25)] backdrop-blur-[1.5px]" aria-hidden="true" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-28 md:py-40" ref={heroRef}>
          <div className="text-center max-w-5xl mx-auto">
            <h1 className="text-4xl md:text-6xl font-extrabold mb-8 tracking-tight leading-tight text-white drop-shadow-[0_6px_20px_rgba(0,0,0,0.6)]">
              {titleWords.map((word, index) => (
                <span key={index} className="inline-block hero-title-word pr-2">
                  {word === 'AI' ? <span className="text-yellow-300 drop-shadow-[0_2px_6px_rgba(0,0,0,0.5)]">{word}</span> : word}
                </span>
              ))}
            </h1>
            <p className="text-lg md:text-2xl mb-12 text-blue-50 max-w-3xl mx-auto hero-subtitle font-medium leading-relaxed drop-shadow-[0_3px_12px_rgba(0,0,0,0.6)]">
              Leverage artificial intelligence for resume screening, job matching, and personalized career counseling.
            </p>
            <div className="flex flex-col sm:flex-row gap-5 justify-center hero-buttons">
              <Link
                to="/signup"
                className="relative group bg-yellow-400 hover:bg-yellow-300 text-gray-900 px-10 py-4 rounded-xl text-lg font-semibold transition-all transform hover:scale-[1.04] shadow-[0_8px_24px_-6px_rgba(0,0,0,0.4)]"
              >
                <span className="relative z-10">Get Started Free</span>
              </Link>
              <Link
                to="/jobs"
                className="relative bg-white/90 text-blue-700 hover:bg-white hover:text-blue-800 px-10 py-4 rounded-xl text-lg font-semibold transition-all shadow-[0_8px_24px_-6px_rgba(0,0,0,0.35)]"
              >
                Explore Jobs
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              Powered by Artificial Intelligence
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Our AI-driven platform transforms how you search for jobs and plan your career.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {features.map((feature, index) => (
              <motion.div
                key={index}
                className="text-center p-6 rounded-xl bg-gray-50 hover:shadow-xl hover:-translate-y-2 transition-all duration-300"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, amount: 0.5 }}
                transition={{ duration: 0.6, delay: index * 0.1 }}
              >
                <div className="inline-flex items-center justify-center w-16 h-16 bg-blue-100 text-blue-600 rounded-full mb-4">
                  <feature.icon className="h-8 w-8" />
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">{feature.title}</h3>
                <p className="text-gray-600">{feature.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Testimonials Section */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              Success Stories
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              See how TalentForge has helped professionals land their dream jobs.
            </p>
          </div>
          <TestimonialCarousel />
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-gray-900 text-white">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl md:text-4xl font-bold mb-4">
            Ready to Transform Your Career?
          </h2>
          <p className="text-xl text-gray-300 mb-8">
            Join thousands of professionals who have found their dream jobs with TalentForge.
          </p>
          <Link
            to="/signup"
            className="bg-blue-600 hover:bg-blue-500 text-white px-8 py-4 rounded-lg text-lg font-semibold transition-transform transform hover:scale-105 inline-flex items-center"
          >
            <Zap className="h-5 w-5 mr-2" />
            Start Your Journey
          </Link>
        </div>
      </section>
    </motion.div>
  );
};

export default LandingPage;
