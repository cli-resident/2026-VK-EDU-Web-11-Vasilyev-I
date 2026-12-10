from django.db.models import F, Sum
from django.db.models.signals import pre_save, post_save, pre_delete, post_delete, m2m_changed
from django.dispatch import receiver

from core.models import Profile
from .models import Answer, AnswerLike, Question, QuestionLike


def change_count(model, object_id, field, amount):
    if object_id and amount:
        model.objects.filter(pk=object_id).update(**{field: F(field) + amount})


def change_rating(model, object_id, amount):
    if not amount:
        return
    author_id = model.objects.filter(pk=object_id).values_list('author_id', flat=True).first()
    change_count(model, object_id, 'rating', amount)
    Profile.objects.filter(user_id=author_id).update(rating=F('rating') + amount)


@receiver(pre_save, sender=Answer)
@receiver(pre_save, sender=Question)
@receiver(pre_save, sender=QuestionLike)
@receiver(pre_save, sender=AnswerLike)
def remember_previous(sender, instance, raw=False, **kwargs):
    if not raw:
        instance.previous = sender.objects.filter(pk=instance.pk).values().first() if instance.pk else None


@receiver(post_save, sender=QuestionLike)
@receiver(post_save, sender=AnswerLike)
def update_vote(sender, instance, raw=False, **kwargs):
    if raw:
        return
    field, model = ('question_id', Question) if sender is QuestionLike else ('answer_id', Answer)
    previous = instance.previous
    object_id = getattr(instance, field)
    if previous and previous[field] == object_id:
        change_rating(model, object_id, instance.value - previous['value'])
    else:
        if previous:
            change_rating(model, previous[field], -previous['value'])
        change_rating(model, object_id, instance.value)


@receiver(post_delete, sender=QuestionLike)
@receiver(post_delete, sender=AnswerLike)
def delete_vote(sender, instance, **kwargs):
    field, model = ('question_id', Question) if sender is QuestionLike else ('answer_id', Answer)
    change_rating(model, getattr(instance, field), -instance.value)


@receiver(post_save, sender=Answer)
@receiver(post_save, sender=Question)
def update_content(sender, instance, raw=False, **kwargs):
    if raw:
        return
    previous = instance.previous
    if sender is Answer:
        old_question = previous['question_id'] if previous else None
        if old_question != instance.question_id:
            change_count(Question, old_question, 'answers_count', -1)
            change_count(Question, instance.question_id, 'answers_count', 1)
    if previous:
        Profile.objects.filter(user_id=previous['author_id']).update(rating=F('rating') - previous['rating'])
    Profile.objects.filter(user_id=instance.author_id).update(rating=F('rating') + instance.rating)


@receiver(pre_delete, sender=Question)
@receiver(pre_delete, sender=Answer)
def delete_content(sender, instance, **kwargs):
    current_rating = sender.objects.filter(pk=instance.pk).values_list('rating', flat=True).first() or 0
    votes_rating = instance.votes.aggregate(total=Sum('value'))['total'] or 0
    Profile.objects.filter(user_id=instance.author_id).update(rating=F('rating') - current_rating + votes_rating)
    if sender is Answer:
        change_count(Question, instance.question_id, 'answers_count', -1)
    else:
        from .models import Tag
        Tag.objects.filter(questions=instance).update(questions_count=F('questions_count') - 1)


@receiver(m2m_changed, sender=Question.tags.through)
def update_tags(sender, instance, action, reverse, pk_set, **kwargs):
    from .models import Tag
    if action == 'pre_remove':
        related = instance.questions if reverse else instance.tags
        instance.removed_ids = list(related.filter(pk__in=pk_set).values_list('pk', flat=True))
    if action == 'pre_clear':
        instance.cleared_ids = list(instance.questions.values_list('pk', flat=True)) if reverse else list(instance.tags.values_list('pk', flat=True))
    if action not in ['post_add', 'post_remove', 'post_clear']:
        return
    ids = instance.cleared_ids if action == 'post_clear' else instance.removed_ids if action == 'post_remove' else pk_set
    amount = 1 if action == 'post_add' else -1
    if reverse:
        change_count(Tag, instance.pk, 'questions_count', amount * len(ids))
    else:
        Tag.objects.filter(pk__in=ids).update(questions_count=F('questions_count') + amount)
