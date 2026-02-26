document.addEventListener('DOMContentLoaded', () => {
    // Shared Intersection Observer for scroll animations
    const observerOptions = {
        threshold: 0.1
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('active');
            }
        });
    }, observerOptions);

    document.querySelectorAll('.reveal').forEach(el => observer.observe(el));

    // Navbar scroll effect
    const navbar = document.getElementById('navbar');
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    });

    // Handle Reservation Click
    document.addEventListener('click', (e) => {
        if (e.target.classList.contains('reserve-btn')) {
            alert('Reservation Successful! We will notify the chef.');
            e.target.innerText = 'Reserved';
            e.target.style.backgroundColor = '#8B5E3C';
            e.target.disabled = true;
        }
    });
});
