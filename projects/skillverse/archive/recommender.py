"""AI-powered learning recommendation engine for SkillVerse."""

from database.models import Skill, Lesson, Quiz, UserProgress, QuizResult


def get_recommendations(user):
    """Generate personalized learning recommendations based on user progress and performance."""

    recommendations = []

    # Get all skills and user progress
    all_skills = Skill.query.all()
    completed_lessons = UserProgress.query.filter_by(user_id=user.id, completed=True).all()
    quiz_results = QuizResult.query.filter_by(user_id=user.id).all()

    completed_lesson_ids = {lp.lesson_id for lp in completed_lessons}
    completed_skill_ids = {lp.skill_id for lp in completed_lessons}

    # 1. Continue where you left off
    for skill in all_skills:
        if skill.unlock_level > user.level:
            continue
        incomplete_lessons = Lesson.query.filter(
            Lesson.skill_id == skill.id,
            ~Lesson.id.in_(completed_lesson_ids)
        ).order_by(Lesson.order).first()

        if incomplete_lessons:
            total_in_skill = Lesson.query.filter_by(skill_id=skill.id).count()
            done_in_skill = len([l for l in completed_lessons if l.skill_id == skill.id])

            recommendations.append({
                'type': 'continue',
                'title': f'Continue {skill.name}',
                'description': f'You have {total_in_skill - done_in_skill} lessons remaining in {skill.name}. Keep going!',
                'skill': skill,
                'lesson': incomplete_lessons,
                'icon': skill.icon,
                'priority': 1,
                'reason': 'Resume your current learning path'
            })

    # 2. Weak areas - skills with low quiz scores
    skill_scores = {}
    for qr in quiz_results:
        quiz = Quiz.query.get(qr.quiz_id)
        if quiz:
            if quiz.skill_id not in skill_scores:
                skill_scores[quiz.skill_id] = []
            skill_scores[quiz.skill_id].append(qr.score)

    for skill_id, scores in skill_scores.items():
        avg_score = sum(scores) / len(scores) if scores else 0
        if avg_score < 70:
            skill = Skill.query.get(skill_id)
            if skill and skill.unlock_level <= user.level:
                recommendations.append({
                    'type': 'improve',
                    'title': f'Improve {skill.name}',
                    'description': f'Your average score is {int(avg_score)}%. Review lessons to strengthen your understanding.',
                    'skill': skill,
                    'lesson': None,
                    'icon': '\u21a9\ufe0f',
                    'priority': 2,
                    'reason': 'Your quiz scores indicate areas for improvement'
                })

    # 3. New skills to explore
    for skill in all_skills:
        if skill.unlock_level <= user.level and skill.id not in completed_skill_ids:
            recommendations.append({
                'type': 'new',
                'title': f'Start {skill.name}',
                'description': skill.description or f'Begin your {skill.name} learning adventure!',
                'skill': skill,
                'lesson': None,
                'icon': '\U0001f31f',
                'priority': 3,
                'reason': 'A new skill available at your level'
            })

    # 4. Quiz recommendations for completed skills
    for skill in all_skills:
        if skill.unlock_level > user.level:
            continue
        total_lessons = Lesson.query.filter_by(skill_id=skill.id).count()
        done = len([l for l in completed_lessons if l.skill_id == skill.id])

        if total_lessons > 0 and done >= total_lessons // 2:
            quiz = Quiz.query.filter_by(skill_id=skill.id).first()
            if quiz:
                existing_results = [qr for qr in quiz_results if qr.quiz_id == quiz.id]
                if not existing_results or max(r.score for r in existing_results) < 80:
                    recommendations.append({
                        'type': 'quiz',
                        'title': f'Take Quiz: {quiz.title}',
                        'description': f'Test your {skill.name} knowledge. Earn up to {quiz.xp_reward} XP!',
                        'skill': skill,
                        'lesson': None,
                        'icon': '\U0001f9e0',
                        'priority': 2,
                        'reason': 'You have enough knowledge to attempt this quiz'
                    })

    # 5. Challenge recommendations for high performers
    if user.level >= 3 and quiz_results:
        avg_score = sum(r.score for r in quiz_results) / len(quiz_results)
        if avg_score >= 80:
            advanced = [s for s in all_skills if s.difficulty == 'advanced' and s.unlock_level <= user.level]
            for skill in advanced[:1]:
                recommendations.append({
                    'type': 'challenge',
                    'title': f'Challenge: {skill.name}',
                    'description': f'Your strong performance qualifies you for advanced {skill.name} content!',
                    'skill': skill,
                    'lesson': None,
                    'icon': '\u2694\ufe0f',
                    'priority': 4,
                    'reason': 'Your high scores show you are ready for advanced material'
                })

    # Sort by priority
    recommendations.sort(key=lambda x: x['priority'])

    # Return top recommendations
    return recommendations[:8]
