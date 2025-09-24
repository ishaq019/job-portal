import React from 'react';
import useEmblaCarousel from 'embla-carousel-react';
import { ArrowLeft, ArrowRight, Star } from 'lucide-react';
import { motion } from 'framer-motion';

const testimonials = [
  {
    quote: 'TalentForge streamlined our hiring process and surfaced high-quality candidates we would have otherwise missed.',
    name: 'Alex Johnson',
    title: 'Engineering Manager',
    avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Alex'
  },
  {
    quote: 'The resume analysis gave me actionable insights that helped me land interviews faster.',
    name: 'Maria Gomez',
    title: 'Data Analyst',
    avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Maria'
  },
  {
    quote: 'Our time-to-hire dropped significantly thanks to intelligent screening and match scoring.',
    name: 'Samuel Wright',
    title: 'Head of Talent',
    avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Samuel'
  },
  {
    quote: 'I love how the platform highlights strengths and improvements in my resume instantly.',
    name: 'Priya Desai',
    title: 'Product Designer',
    avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Priya'
  },
  {
    quote: 'A sleek experience with powerful AI features—TalentForge is now essential to our recruiting toolkit.',
    name: 'Liam O’Connor',
    title: 'Recruitment Lead',
    avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Liam'
  }
];

const TestimonialCarousel = () => {
  const [emblaRef, emblaApi] = useEmblaCarousel({ loop: true });

  const scrollPrev = () => emblaApi && emblaApi.scrollPrev();
  const scrollNext = () => emblaApi && emblaApi.scrollNext();

  return (
    <motion.div 
      className="relative"
      initial={{ opacity: 0, y: 50 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.3 }}
      transition={{ duration: 0.8 }}
    >
      <div className="embla" ref={emblaRef}>
        <div className="embla__container">
          {testimonials.map((testimonial, index) => (
            <div className="embla__slide p-4" key={index}>
              <div className="bg-white rounded-lg shadow-lg p-8 h-full flex flex-col justify-center items-center text-center">
                <img
                  src={testimonial.avatar}
                  alt={testimonial.name}
                  className="w-20 h-20 rounded-full mb-4 border-4 border-blue-200"
                />
                <div className="flex text-yellow-400 mb-4">
                  {[...Array(5)].map((_, i) => (
                    <Star key={i} className="h-5 w-5 fill-current" />
                  ))}
                </div>
                <p className="text-gray-600 italic mb-6">"{testimonial.quote}"</p>
                <h4 className="font-bold text-gray-900">{testimonial.name}</h4>
                <p className="text-sm text-gray-500">{testimonial.title}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
      <button
        onClick={scrollPrev}
        className="absolute top-1/2 left-0 md:-left-4 transform -translate-y-1/2 bg-white rounded-full p-2 shadow-md hover:bg-gray-100 transition"
      >
        <ArrowLeft className="h-6 w-6 text-gray-700" />
      </button>
      <button
        onClick={scrollNext}
        className="absolute top-1/2 right-0 md:-right-4 transform -translate-y-1/2 bg-white rounded-full p-2 shadow-md hover:bg-gray-100 transition"
      >
        <ArrowRight className="h-6 w-6 text-gray-700" />
      </button>
    </motion.div>
  );
};

export default TestimonialCarousel;
