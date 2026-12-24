/**
 * SkillVerse UI and Interaction Helpers
 */

document.addEventListener('DOMContentLoaded', function () {
    // Auto-dismiss flash notifications after 5 seconds
    const flashMessages = document.querySelectorAll('.flash');
    flashMessages.forEach(flash => {
        flash.style.cursor = 'pointer';
        flash.title = 'Click to dismiss';
        flash.addEventListener('click', () => {
            flash.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
            flash.style.opacity = '0';
            flash.style.transform = 'translateY(-10px)';
            setTimeout(() => flash.remove(), 400);
        });

        setTimeout(() => {
            if (flash && flash.parentNode) {
                flash.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
                flash.style.opacity = '0';
                flash.style.transform = 'translateY(-10px)';
                setTimeout(() => flash.remove(), 500);
            }
        }, 5000);
    });
});