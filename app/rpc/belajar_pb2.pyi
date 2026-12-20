from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Empty(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class StringList(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, values: _Optional[_Iterable[str]] = ...) -> None: ...

class IntList(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedScalarFieldContainer[int]
    def __init__(self, values: _Optional[_Iterable[int]] = ...) -> None: ...

class IntValue(_message.Message):
    __slots__ = ("int",)
    INT_FIELD_NUMBER: _ClassVar[int]
    int: int
    def __init__(self, int: _Optional[int] = ...) -> None: ...

class NullableIntList(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedCompositeFieldContainer[IntValue]
    def __init__(self, values: _Optional[_Iterable[_Union[IntValue, _Mapping]]] = ...) -> None: ...

class ScalarValue(_message.Message):
    __slots__ = ("int", "str")
    INT_FIELD_NUMBER: _ClassVar[int]
    STR_FIELD_NUMBER: _ClassVar[int]
    int: int
    str: str
    def __init__(self, int: _Optional[int] = ..., str: _Optional[str] = ...) -> None: ...

class IntMap(_message.Message):
    __slots__ = ("values",)
    class ValuesEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.ScalarMap[str, int]
    def __init__(self, values: _Optional[_Mapping[str, int]] = ...) -> None: ...

class User(_message.Message):
    __slots__ = ("id", "email")
    ID_FIELD_NUMBER: _ClassVar[int]
    EMAIL_FIELD_NUMBER: _ClassVar[int]
    id: int
    email: str
    def __init__(self, id: _Optional[int] = ..., email: _Optional[str] = ...) -> None: ...

class Credentials(_message.Message):
    __slots__ = ("email", "password")
    EMAIL_FIELD_NUMBER: _ClassVar[int]
    PASSWORD_FIELD_NUMBER: _ClassVar[int]
    email: str
    password: str
    def __init__(self, email: _Optional[str] = ..., password: _Optional[str] = ...) -> None: ...

class AffixPart(_message.Message):
    __slots__ = ("base", "affix")
    BASE_FIELD_NUMBER: _ClassVar[int]
    AFFIX_FIELD_NUMBER: _ClassVar[int]
    base: str
    affix: str
    def __init__(self, base: _Optional[str] = ..., affix: _Optional[str] = ...) -> None: ...

class AffixPartMap(_message.Message):
    __slots__ = ("values",)
    class ValuesEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: AffixPart
        def __init__(self, key: _Optional[str] = ..., value: _Optional[_Union[AffixPart, _Mapping]] = ...) -> None: ...
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.MessageMap[str, AffixPart]
    def __init__(self, values: _Optional[_Mapping[str, AffixPart]] = ...) -> None: ...

class Lesson(_message.Message):
    __slots__ = ("id", "title", "section", "items", "parts")
    ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    SECTION_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    PARTS_FIELD_NUMBER: _ClassVar[int]
    id: str
    title: str
    section: str
    items: _containers.RepeatedScalarFieldContainer[str]
    parts: AffixPartMap
    def __init__(self, id: _Optional[str] = ..., title: _Optional[str] = ..., section: _Optional[str] = ..., items: _Optional[_Iterable[str]] = ..., parts: _Optional[_Union[AffixPartMap, _Mapping]] = ...) -> None: ...

class Stage(_message.Message):
    __slots__ = ("number", "kind", "title", "example", "description", "tip", "exam_size", "lessons")
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    EXAMPLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    TIP_FIELD_NUMBER: _ClassVar[int]
    EXAM_SIZE_FIELD_NUMBER: _ClassVar[int]
    LESSONS_FIELD_NUMBER: _ClassVar[int]
    number: int
    kind: str
    title: str
    example: str
    description: str
    tip: str
    exam_size: int
    lessons: _containers.RepeatedCompositeFieldContainer[Lesson]
    def __init__(self, number: _Optional[int] = ..., kind: _Optional[str] = ..., title: _Optional[str] = ..., example: _Optional[str] = ..., description: _Optional[str] = ..., tip: _Optional[str] = ..., exam_size: _Optional[int] = ..., lessons: _Optional[_Iterable[_Union[Lesson, _Mapping]]] = ...) -> None: ...

class Curriculum(_message.Message):
    __slots__ = ("pass_score", "warm_up_from", "stages")
    PASS_SCORE_FIELD_NUMBER: _ClassVar[int]
    WARM_UP_FROM_FIELD_NUMBER: _ClassVar[int]
    STAGES_FIELD_NUMBER: _ClassVar[int]
    pass_score: int
    warm_up_from: int
    stages: _containers.RepeatedCompositeFieldContainer[Stage]
    def __init__(self, pass_score: _Optional[int] = ..., warm_up_from: _Optional[int] = ..., stages: _Optional[_Iterable[_Union[Stage, _Mapping]]] = ...) -> None: ...

class Rule(_message.Message):
    __slots__ = ("title", "about", "url")
    TITLE_FIELD_NUMBER: _ClassVar[int]
    ABOUT_FIELD_NUMBER: _ClassVar[int]
    URL_FIELD_NUMBER: _ClassVar[int]
    title: str
    about: str
    url: str
    def __init__(self, title: _Optional[str] = ..., about: _Optional[str] = ..., url: _Optional[str] = ...) -> None: ...

class Book(_message.Message):
    __slots__ = ("link", "note", "title", "detail", "url")
    LINK_FIELD_NUMBER: _ClassVar[int]
    NOTE_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DETAIL_FIELD_NUMBER: _ClassVar[int]
    URL_FIELD_NUMBER: _ClassVar[int]
    link: str
    note: str
    title: str
    detail: str
    url: str
    def __init__(self, link: _Optional[str] = ..., note: _Optional[str] = ..., title: _Optional[str] = ..., detail: _Optional[str] = ..., url: _Optional[str] = ...) -> None: ...

class Outcome(_message.Message):
    __slots__ = ("element", "text", "trained")
    ELEMENT_FIELD_NUMBER: _ClassVar[int]
    TEXT_FIELD_NUMBER: _ClassVar[int]
    TRAINED_FIELD_NUMBER: _ClassVar[int]
    element: str
    text: str
    trained: bool
    def __init__(self, element: _Optional[str] = ..., text: _Optional[str] = ..., trained: _Optional[bool] = ...) -> None: ...

class CurriculumUnit(_message.Message):
    __slots__ = ("number", "title", "goal", "chapter", "elements")
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    GOAL_FIELD_NUMBER: _ClassVar[int]
    CHAPTER_FIELD_NUMBER: _ClassVar[int]
    ELEMENTS_FIELD_NUMBER: _ClassVar[int]
    number: int
    title: str
    goal: str
    chapter: str
    elements: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, number: _Optional[int] = ..., title: _Optional[str] = ..., goal: _Optional[str] = ..., chapter: _Optional[str] = ..., elements: _Optional[_Iterable[str]] = ...) -> None: ...

class CurriculumSubject(_message.Message):
    __slots__ = ("id", "title", "book", "outcomes", "units")
    ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    BOOK_FIELD_NUMBER: _ClassVar[int]
    OUTCOMES_FIELD_NUMBER: _ClassVar[int]
    UNITS_FIELD_NUMBER: _ClassVar[int]
    id: str
    title: str
    book: Book
    outcomes: _containers.RepeatedCompositeFieldContainer[Outcome]
    units: _containers.RepeatedCompositeFieldContainer[CurriculumUnit]
    def __init__(self, id: _Optional[str] = ..., title: _Optional[str] = ..., book: _Optional[_Union[Book, _Mapping]] = ..., outcomes: _Optional[_Iterable[_Union[Outcome, _Mapping]]] = ..., units: _Optional[_Iterable[_Union[CurriculumUnit, _Mapping]]] = ...) -> None: ...

class CurriculumGrade(_message.Message):
    __slots__ = ("grade", "phase", "phase_grades", "subjects")
    GRADE_FIELD_NUMBER: _ClassVar[int]
    PHASE_FIELD_NUMBER: _ClassVar[int]
    PHASE_GRADES_FIELD_NUMBER: _ClassVar[int]
    SUBJECTS_FIELD_NUMBER: _ClassVar[int]
    grade: int
    phase: str
    phase_grades: str
    subjects: _containers.RepeatedCompositeFieldContainer[CurriculumSubject]
    def __init__(self, grade: _Optional[int] = ..., phase: _Optional[str] = ..., phase_grades: _Optional[str] = ..., subjects: _Optional[_Iterable[_Union[CurriculumSubject, _Mapping]]] = ...) -> None: ...

class SchoolCurriculum(_message.Message):
    __slots__ = ("name", "checked", "rules", "grades")
    NAME_FIELD_NUMBER: _ClassVar[int]
    CHECKED_FIELD_NUMBER: _ClassVar[int]
    RULES_FIELD_NUMBER: _ClassVar[int]
    GRADES_FIELD_NUMBER: _ClassVar[int]
    name: str
    checked: str
    rules: _containers.RepeatedCompositeFieldContainer[Rule]
    grades: _containers.RepeatedCompositeFieldContainer[CurriculumGrade]
    def __init__(self, name: _Optional[str] = ..., checked: _Optional[str] = ..., rules: _Optional[_Iterable[_Union[Rule, _Mapping]]] = ..., grades: _Optional[_Iterable[_Union[CurriculumGrade, _Mapping]]] = ...) -> None: ...

class ChildRef(_message.Message):
    __slots__ = ("child_id",)
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    def __init__(self, child_id: _Optional[int] = ...) -> None: ...

class TimeLimits(_message.Message):
    __slots__ = ("huruf", "suku_kata", "kata", "kalimat")
    HURUF_FIELD_NUMBER: _ClassVar[int]
    SUKU_KATA_FIELD_NUMBER: _ClassVar[int]
    KATA_FIELD_NUMBER: _ClassVar[int]
    KALIMAT_FIELD_NUMBER: _ClassVar[int]
    huruf: int
    suku_kata: int
    kata: int
    kalimat: int
    def __init__(self, huruf: _Optional[int] = ..., suku_kata: _Optional[int] = ..., kata: _Optional[int] = ..., kalimat: _Optional[int] = ...) -> None: ...

class ChildProfile(_message.Message):
    __slots__ = ("id", "name", "birth_month", "gender", "time_limits", "arithmetic_time_limits")
    class ArithmeticTimeLimitsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    BIRTH_MONTH_FIELD_NUMBER: _ClassVar[int]
    GENDER_FIELD_NUMBER: _ClassVar[int]
    TIME_LIMITS_FIELD_NUMBER: _ClassVar[int]
    ARITHMETIC_TIME_LIMITS_FIELD_NUMBER: _ClassVar[int]
    id: int
    name: str
    birth_month: str
    gender: str
    time_limits: TimeLimits
    arithmetic_time_limits: _containers.ScalarMap[str, int]
    def __init__(self, id: _Optional[int] = ..., name: _Optional[str] = ..., birth_month: _Optional[str] = ..., gender: _Optional[str] = ..., time_limits: _Optional[_Union[TimeLimits, _Mapping]] = ..., arithmetic_time_limits: _Optional[_Mapping[str, int]] = ...) -> None: ...

class ChildSummary(_message.Message):
    __slots__ = ("id", "name", "birth_month", "gender", "time_limits", "arithmetic_time_limits", "current_stage", "passed_count", "arithmetic_passed", "arithmetic_total", "school_passed", "school_total", "last_activity")
    class ArithmeticTimeLimitsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    BIRTH_MONTH_FIELD_NUMBER: _ClassVar[int]
    GENDER_FIELD_NUMBER: _ClassVar[int]
    TIME_LIMITS_FIELD_NUMBER: _ClassVar[int]
    ARITHMETIC_TIME_LIMITS_FIELD_NUMBER: _ClassVar[int]
    CURRENT_STAGE_FIELD_NUMBER: _ClassVar[int]
    PASSED_COUNT_FIELD_NUMBER: _ClassVar[int]
    ARITHMETIC_PASSED_FIELD_NUMBER: _ClassVar[int]
    ARITHMETIC_TOTAL_FIELD_NUMBER: _ClassVar[int]
    SCHOOL_PASSED_FIELD_NUMBER: _ClassVar[int]
    SCHOOL_TOTAL_FIELD_NUMBER: _ClassVar[int]
    LAST_ACTIVITY_FIELD_NUMBER: _ClassVar[int]
    id: int
    name: str
    birth_month: str
    gender: str
    time_limits: TimeLimits
    arithmetic_time_limits: _containers.ScalarMap[str, int]
    current_stage: int
    passed_count: int
    arithmetic_passed: int
    arithmetic_total: int
    school_passed: int
    school_total: int
    last_activity: str
    def __init__(self, id: _Optional[int] = ..., name: _Optional[str] = ..., birth_month: _Optional[str] = ..., gender: _Optional[str] = ..., time_limits: _Optional[_Union[TimeLimits, _Mapping]] = ..., arithmetic_time_limits: _Optional[_Mapping[str, int]] = ..., current_stage: _Optional[int] = ..., passed_count: _Optional[int] = ..., arithmetic_passed: _Optional[int] = ..., arithmetic_total: _Optional[int] = ..., school_passed: _Optional[int] = ..., school_total: _Optional[int] = ..., last_activity: _Optional[str] = ...) -> None: ...

class ChildSummaryList(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedCompositeFieldContainer[ChildSummary]
    def __init__(self, values: _Optional[_Iterable[_Union[ChildSummary, _Mapping]]] = ...) -> None: ...

class AddChildRequest(_message.Message):
    __slots__ = ("name", "birth_month", "gender")
    NAME_FIELD_NUMBER: _ClassVar[int]
    BIRTH_MONTH_FIELD_NUMBER: _ClassVar[int]
    GENDER_FIELD_NUMBER: _ClassVar[int]
    name: str
    birth_month: str
    gender: str
    def __init__(self, name: _Optional[str] = ..., birth_month: _Optional[str] = ..., gender: _Optional[str] = ...) -> None: ...

class UpdateChildRequest(_message.Message):
    __slots__ = ("child_id", "name", "birth_month", "gender", "time_limits", "arithmetic_time_limits", "fields")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    BIRTH_MONTH_FIELD_NUMBER: _ClassVar[int]
    GENDER_FIELD_NUMBER: _ClassVar[int]
    TIME_LIMITS_FIELD_NUMBER: _ClassVar[int]
    ARITHMETIC_TIME_LIMITS_FIELD_NUMBER: _ClassVar[int]
    FIELDS_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    name: str
    birth_month: str
    gender: str
    time_limits: TimeLimits
    arithmetic_time_limits: IntMap
    fields: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, child_id: _Optional[int] = ..., name: _Optional[str] = ..., birth_month: _Optional[str] = ..., gender: _Optional[str] = ..., time_limits: _Optional[_Union[TimeLimits, _Mapping]] = ..., arithmetic_time_limits: _Optional[_Union[IntMap, _Mapping]] = ..., fields: _Optional[_Iterable[str]] = ...) -> None: ...

class ItemResult(_message.Message):
    __slots__ = ("text", "result", "repeats", "duration_ms", "checks", "undos")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    RESULT_FIELD_NUMBER: _ClassVar[int]
    REPEATS_FIELD_NUMBER: _ClassVar[int]
    DURATION_MS_FIELD_NUMBER: _ClassVar[int]
    CHECKS_FIELD_NUMBER: _ClassVar[int]
    UNDOS_FIELD_NUMBER: _ClassVar[int]
    text: str
    result: str
    repeats: IntList
    duration_ms: int
    checks: NullableIntList
    undos: int
    def __init__(self, text: _Optional[str] = ..., result: _Optional[str] = ..., repeats: _Optional[_Union[IntList, _Mapping]] = ..., duration_ms: _Optional[int] = ..., checks: _Optional[_Union[NullableIntList, _Mapping]] = ..., undos: _Optional[int] = ...) -> None: ...

class Attempt(_message.Message):
    __slots__ = ("id", "stage", "kind", "lesson", "score", "passed", "note", "created_at", "items")
    ID_FIELD_NUMBER: _ClassVar[int]
    STAGE_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    LESSON_FIELD_NUMBER: _ClassVar[int]
    SCORE_FIELD_NUMBER: _ClassVar[int]
    PASSED_FIELD_NUMBER: _ClassVar[int]
    NOTE_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    id: int
    stage: int
    kind: str
    lesson: str
    score: int
    passed: bool
    note: str
    created_at: str
    items: _containers.RepeatedCompositeFieldContainer[ItemResult]
    def __init__(self, id: _Optional[int] = ..., stage: _Optional[int] = ..., kind: _Optional[str] = ..., lesson: _Optional[str] = ..., score: _Optional[int] = ..., passed: _Optional[bool] = ..., note: _Optional[str] = ..., created_at: _Optional[str] = ..., items: _Optional[_Iterable[_Union[ItemResult, _Mapping]]] = ...) -> None: ...

class AttemptList(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedCompositeFieldContainer[Attempt]
    def __init__(self, values: _Optional[_Iterable[_Union[Attempt, _Mapping]]] = ...) -> None: ...

class SaveAttemptRequest(_message.Message):
    __slots__ = ("child_id", "stage", "kind", "lesson", "items", "note")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    STAGE_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    LESSON_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    NOTE_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    stage: int
    kind: str
    lesson: str
    items: _containers.RepeatedCompositeFieldContainer[ItemResult]
    note: str
    def __init__(self, child_id: _Optional[int] = ..., stage: _Optional[int] = ..., kind: _Optional[str] = ..., lesson: _Optional[str] = ..., items: _Optional[_Iterable[_Union[ItemResult, _Mapping]]] = ..., note: _Optional[str] = ...) -> None: ...

class ListAttemptsRequest(_message.Message):
    __slots__ = ("child_id", "stage", "before", "limit")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    STAGE_FIELD_NUMBER: _ClassVar[int]
    BEFORE_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    stage: int
    before: int
    limit: int
    def __init__(self, child_id: _Optional[int] = ..., stage: _Optional[int] = ..., before: _Optional[int] = ..., limit: _Optional[int] = ...) -> None: ...

class PreExamItem(_message.Message):
    __slots__ = ("text", "result", "repeats", "duration_ms")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    RESULT_FIELD_NUMBER: _ClassVar[int]
    REPEATS_FIELD_NUMBER: _ClassVar[int]
    DURATION_MS_FIELD_NUMBER: _ClassVar[int]
    text: str
    result: str
    repeats: IntList
    duration_ms: int
    def __init__(self, text: _Optional[str] = ..., result: _Optional[str] = ..., repeats: _Optional[_Union[IntList, _Mapping]] = ..., duration_ms: _Optional[int] = ...) -> None: ...

class StageProgress(_message.Message):
    __slots__ = ("number", "status", "total", "mastered", "ready_for_exam", "practice_count", "exam_count", "exam_best", "passed_lessons", "results", "slow_ms", "pre_exam", "pre_exam_again")
    class ResultsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_FIELD_NUMBER: _ClassVar[int]
    MASTERED_FIELD_NUMBER: _ClassVar[int]
    READY_FOR_EXAM_FIELD_NUMBER: _ClassVar[int]
    PRACTICE_COUNT_FIELD_NUMBER: _ClassVar[int]
    EXAM_COUNT_FIELD_NUMBER: _ClassVar[int]
    EXAM_BEST_FIELD_NUMBER: _ClassVar[int]
    PASSED_LESSONS_FIELD_NUMBER: _ClassVar[int]
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    SLOW_MS_FIELD_NUMBER: _ClassVar[int]
    PRE_EXAM_FIELD_NUMBER: _ClassVar[int]
    PRE_EXAM_AGAIN_FIELD_NUMBER: _ClassVar[int]
    number: int
    status: str
    total: int
    mastered: int
    ready_for_exam: bool
    practice_count: int
    exam_count: int
    exam_best: int
    passed_lessons: _containers.RepeatedScalarFieldContainer[str]
    results: _containers.ScalarMap[str, str]
    slow_ms: int
    pre_exam: _containers.RepeatedCompositeFieldContainer[PreExamItem]
    pre_exam_again: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, number: _Optional[int] = ..., status: _Optional[str] = ..., total: _Optional[int] = ..., mastered: _Optional[int] = ..., ready_for_exam: _Optional[bool] = ..., practice_count: _Optional[int] = ..., exam_count: _Optional[int] = ..., exam_best: _Optional[int] = ..., passed_lessons: _Optional[_Iterable[str]] = ..., results: _Optional[_Mapping[str, str]] = ..., slow_ms: _Optional[int] = ..., pre_exam: _Optional[_Iterable[_Union[PreExamItem, _Mapping]]] = ..., pre_exam_again: _Optional[_Iterable[str]] = ...) -> None: ...

class Progress(_message.Message):
    __slots__ = ("child", "stages")
    CHILD_FIELD_NUMBER: _ClassVar[int]
    STAGES_FIELD_NUMBER: _ClassVar[int]
    child: ChildProfile
    stages: _containers.RepeatedCompositeFieldContainer[StageProgress]
    def __init__(self, child: _Optional[_Union[ChildProfile, _Mapping]] = ..., stages: _Optional[_Iterable[_Union[StageProgress, _Mapping]]] = ...) -> None: ...

class WarmUpRequest(_message.Message):
    __slots__ = ("child_id", "stage", "lesson")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    STAGE_FIELD_NUMBER: _ClassVar[int]
    LESSON_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    stage: int
    lesson: str
    def __init__(self, child_id: _Optional[int] = ..., stage: _Optional[int] = ..., lesson: _Optional[str] = ...) -> None: ...

class AffixWarmUp(_message.Message):
    __slots__ = ("text", "affix", "word")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    AFFIX_FIELD_NUMBER: _ClassVar[int]
    WORD_FIELD_NUMBER: _ClassVar[int]
    text: str
    affix: str
    word: str
    def __init__(self, text: _Optional[str] = ..., affix: _Optional[str] = ..., word: _Optional[str] = ...) -> None: ...

class WarmUpValue(_message.Message):
    __slots__ = ("text", "affix")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    AFFIX_FIELD_NUMBER: _ClassVar[int]
    text: str
    affix: AffixWarmUp
    def __init__(self, text: _Optional[str] = ..., affix: _Optional[_Union[AffixWarmUp, _Mapping]] = ...) -> None: ...

class WarmUp(_message.Message):
    __slots__ = ("items",)
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    items: _containers.RepeatedCompositeFieldContainer[WarmUpValue]
    def __init__(self, items: _Optional[_Iterable[_Union[WarmUpValue, _Mapping]]] = ...) -> None: ...

class StageRef(_message.Message):
    __slots__ = ("child_id", "number")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    number: int
    def __init__(self, child_id: _Optional[int] = ..., number: _Optional[int] = ...) -> None: ...

class Exam(_message.Message):
    __slots__ = ("items", "slow_ms")
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    SLOW_MS_FIELD_NUMBER: _ClassVar[int]
    items: _containers.RepeatedScalarFieldContainer[str]
    slow_ms: int
    def __init__(self, items: _Optional[_Iterable[str]] = ..., slow_ms: _Optional[int] = ...) -> None: ...

class EvaluationRow(_message.Message):
    __slots__ = ("text", "repeats", "readings", "last", "sources")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    REPEATS_FIELD_NUMBER: _ClassVar[int]
    READINGS_FIELD_NUMBER: _ClassVar[int]
    LAST_FIELD_NUMBER: _ClassVar[int]
    SOURCES_FIELD_NUMBER: _ClassVar[int]
    text: str
    repeats: int
    readings: int
    last: int
    sources: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, text: _Optional[str] = ..., repeats: _Optional[int] = ..., readings: _Optional[int] = ..., last: _Optional[int] = ..., sources: _Optional[_Iterable[str]] = ...) -> None: ...

class Evaluation(_message.Message):
    __slots__ = ("huruf", "suku_kata", "kata", "kalimat")
    HURUF_FIELD_NUMBER: _ClassVar[int]
    SUKU_KATA_FIELD_NUMBER: _ClassVar[int]
    KATA_FIELD_NUMBER: _ClassVar[int]
    KALIMAT_FIELD_NUMBER: _ClassVar[int]
    huruf: _containers.RepeatedCompositeFieldContainer[EvaluationRow]
    suku_kata: _containers.RepeatedCompositeFieldContainer[EvaluationRow]
    kata: _containers.RepeatedCompositeFieldContainer[EvaluationRow]
    kalimat: _containers.RepeatedCompositeFieldContainer[EvaluationRow]
    def __init__(self, huruf: _Optional[_Iterable[_Union[EvaluationRow, _Mapping]]] = ..., suku_kata: _Optional[_Iterable[_Union[EvaluationRow, _Mapping]]] = ..., kata: _Optional[_Iterable[_Union[EvaluationRow, _Mapping]]] = ..., kalimat: _Optional[_Iterable[_Union[EvaluationRow, _Mapping]]] = ...) -> None: ...

class ReadingTimeRow(_message.Message):
    __slots__ = ("text", "average_ms", "last_ms", "longest_ms")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_MS_FIELD_NUMBER: _ClassVar[int]
    LAST_MS_FIELD_NUMBER: _ClassVar[int]
    LONGEST_MS_FIELD_NUMBER: _ClassVar[int]
    text: str
    average_ms: int
    last_ms: int
    longest_ms: int
    def __init__(self, text: _Optional[str] = ..., average_ms: _Optional[int] = ..., last_ms: _Optional[int] = ..., longest_ms: _Optional[int] = ...) -> None: ...

class ReadingTimes(_message.Message):
    __slots__ = ("huruf", "suku_kata", "kata", "kalimat")
    HURUF_FIELD_NUMBER: _ClassVar[int]
    SUKU_KATA_FIELD_NUMBER: _ClassVar[int]
    KATA_FIELD_NUMBER: _ClassVar[int]
    KALIMAT_FIELD_NUMBER: _ClassVar[int]
    huruf: _containers.RepeatedCompositeFieldContainer[ReadingTimeRow]
    suku_kata: _containers.RepeatedCompositeFieldContainer[ReadingTimeRow]
    kata: _containers.RepeatedCompositeFieldContainer[ReadingTimeRow]
    kalimat: _containers.RepeatedCompositeFieldContainer[ReadingTimeRow]
    def __init__(self, huruf: _Optional[_Iterable[_Union[ReadingTimeRow, _Mapping]]] = ..., suku_kata: _Optional[_Iterable[_Union[ReadingTimeRow, _Mapping]]] = ..., kata: _Optional[_Iterable[_Union[ReadingTimeRow, _Mapping]]] = ..., kalimat: _Optional[_Iterable[_Union[ReadingTimeRow, _Mapping]]] = ...) -> None: ...

class OverlapRow(_message.Message):
    __slots__ = ("text", "repeats", "average_ms")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    REPEATS_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_MS_FIELD_NUMBER: _ClassVar[int]
    text: str
    repeats: int
    average_ms: int
    def __init__(self, text: _Optional[str] = ..., repeats: _Optional[int] = ..., average_ms: _Optional[int] = ...) -> None: ...

class Overlap(_message.Message):
    __slots__ = ("huruf", "suku_kata", "kata", "kalimat")
    HURUF_FIELD_NUMBER: _ClassVar[int]
    SUKU_KATA_FIELD_NUMBER: _ClassVar[int]
    KATA_FIELD_NUMBER: _ClassVar[int]
    KALIMAT_FIELD_NUMBER: _ClassVar[int]
    huruf: _containers.RepeatedCompositeFieldContainer[OverlapRow]
    suku_kata: _containers.RepeatedCompositeFieldContainer[OverlapRow]
    kata: _containers.RepeatedCompositeFieldContainer[OverlapRow]
    kalimat: _containers.RepeatedCompositeFieldContainer[OverlapRow]
    def __init__(self, huruf: _Optional[_Iterable[_Union[OverlapRow, _Mapping]]] = ..., suku_kata: _Optional[_Iterable[_Union[OverlapRow, _Mapping]]] = ..., kata: _Optional[_Iterable[_Union[OverlapRow, _Mapping]]] = ..., kalimat: _Optional[_Iterable[_Union[OverlapRow, _Mapping]]] = ...) -> None: ...

class SkillRow(_message.Message):
    __slots__ = ("text", "kind", "readings", "right", "repeats", "average_pause_ms", "budget_ms", "reasons")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    READINGS_FIELD_NUMBER: _ClassVar[int]
    RIGHT_FIELD_NUMBER: _ClassVar[int]
    REPEATS_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_PAUSE_MS_FIELD_NUMBER: _ClassVar[int]
    BUDGET_MS_FIELD_NUMBER: _ClassVar[int]
    REASONS_FIELD_NUMBER: _ClassVar[int]
    text: str
    kind: str
    readings: int
    right: int
    repeats: int
    average_pause_ms: int
    budget_ms: int
    reasons: StringList
    def __init__(self, text: _Optional[str] = ..., kind: _Optional[str] = ..., readings: _Optional[int] = ..., right: _Optional[int] = ..., repeats: _Optional[int] = ..., average_pause_ms: _Optional[int] = ..., budget_ms: _Optional[int] = ..., reasons: _Optional[_Union[StringList, _Mapping]] = ...) -> None: ...

class Change(_message.Message):
    __slots__ = ("now", "before")
    NOW_FIELD_NUMBER: _ClassVar[int]
    BEFORE_FIELD_NUMBER: _ClassVar[int]
    now: int
    before: int
    def __init__(self, now: _Optional[int] = ..., before: _Optional[int] = ...) -> None: ...

class SkillReport(_message.Message):
    __slots__ = ("readings", "strengths", "strength_count", "focus", "focus_count", "trend_days", "accuracy", "pause_ms")
    READINGS_FIELD_NUMBER: _ClassVar[int]
    STRENGTHS_FIELD_NUMBER: _ClassVar[int]
    STRENGTH_COUNT_FIELD_NUMBER: _ClassVar[int]
    FOCUS_FIELD_NUMBER: _ClassVar[int]
    FOCUS_COUNT_FIELD_NUMBER: _ClassVar[int]
    TREND_DAYS_FIELD_NUMBER: _ClassVar[int]
    ACCURACY_FIELD_NUMBER: _ClassVar[int]
    PAUSE_MS_FIELD_NUMBER: _ClassVar[int]
    readings: int
    strengths: _containers.RepeatedCompositeFieldContainer[SkillRow]
    strength_count: int
    focus: _containers.RepeatedCompositeFieldContainer[SkillRow]
    focus_count: int
    trend_days: int
    accuracy: Change
    pause_ms: Change
    def __init__(self, readings: _Optional[int] = ..., strengths: _Optional[_Iterable[_Union[SkillRow, _Mapping]]] = ..., strength_count: _Optional[int] = ..., focus: _Optional[_Iterable[_Union[SkillRow, _Mapping]]] = ..., focus_count: _Optional[int] = ..., trend_days: _Optional[int] = ..., accuracy: _Optional[_Union[Change, _Mapping]] = ..., pause_ms: _Optional[_Union[Change, _Mapping]] = ...) -> None: ...

class Dimension(_message.Message):
    __slots__ = ("key", "label", "source", "score", "evidence", "needed", "unit")
    KEY_FIELD_NUMBER: _ClassVar[int]
    LABEL_FIELD_NUMBER: _ClassVar[int]
    SOURCE_FIELD_NUMBER: _ClassVar[int]
    SCORE_FIELD_NUMBER: _ClassVar[int]
    EVIDENCE_FIELD_NUMBER: _ClassVar[int]
    NEEDED_FIELD_NUMBER: _ClassVar[int]
    UNIT_FIELD_NUMBER: _ClassVar[int]
    key: str
    label: str
    source: str
    score: int
    evidence: int
    needed: int
    unit: str
    def __init__(self, key: _Optional[str] = ..., label: _Optional[str] = ..., source: _Optional[str] = ..., score: _Optional[int] = ..., evidence: _Optional[int] = ..., needed: _Optional[int] = ..., unit: _Optional[str] = ...) -> None: ...

class Finding(_message.Message):
    __slots__ = ("text", "detail", "score")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    DETAIL_FIELD_NUMBER: _ClassVar[int]
    SCORE_FIELD_NUMBER: _ClassVar[int]
    text: str
    detail: str
    score: int
    def __init__(self, text: _Optional[str] = ..., detail: _Optional[str] = ..., score: _Optional[int] = ...) -> None: ...

class Domain(_message.Message):
    __slots__ = ("score", "band", "confidence", "evidence", "dimensions", "strengths", "weaknesses")
    SCORE_FIELD_NUMBER: _ClassVar[int]
    BAND_FIELD_NUMBER: _ClassVar[int]
    CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    EVIDENCE_FIELD_NUMBER: _ClassVar[int]
    DIMENSIONS_FIELD_NUMBER: _ClassVar[int]
    STRENGTHS_FIELD_NUMBER: _ClassVar[int]
    WEAKNESSES_FIELD_NUMBER: _ClassVar[int]
    score: int
    band: str
    confidence: str
    evidence: int
    dimensions: _containers.RepeatedCompositeFieldContainer[Dimension]
    strengths: _containers.RepeatedCompositeFieldContainer[Finding]
    weaknesses: _containers.RepeatedCompositeFieldContainer[Finding]
    def __init__(self, score: _Optional[int] = ..., band: _Optional[str] = ..., confidence: _Optional[str] = ..., evidence: _Optional[int] = ..., dimensions: _Optional[_Iterable[_Union[Dimension, _Mapping]]] = ..., strengths: _Optional[_Iterable[_Union[Finding, _Mapping]]] = ..., weaknesses: _Optional[_Iterable[_Union[Finding, _Mapping]]] = ...) -> None: ...

class Signal(_message.Message):
    __slots__ = ("key", "reading", "counting", "plain", "calm")
    KEY_FIELD_NUMBER: _ClassVar[int]
    READING_FIELD_NUMBER: _ClassVar[int]
    COUNTING_FIELD_NUMBER: _ClassVar[int]
    PLAIN_FIELD_NUMBER: _ClassVar[int]
    CALM_FIELD_NUMBER: _ClassVar[int]
    key: str
    reading: int
    counting: int
    plain: int
    calm: int
    def __init__(self, key: _Optional[str] = ..., reading: _Optional[int] = ..., counting: _Optional[int] = ..., plain: _Optional[int] = ..., calm: _Optional[int] = ...) -> None: ...

class Potential(_message.Message):
    __slots__ = ("linguistik", "logika", "irisan", "kebiasaan", "signals", "tendency", "min_evidence", "fokus")
    LINGUISTIK_FIELD_NUMBER: _ClassVar[int]
    LOGIKA_FIELD_NUMBER: _ClassVar[int]
    IRISAN_FIELD_NUMBER: _ClassVar[int]
    KEBIASAAN_FIELD_NUMBER: _ClassVar[int]
    SIGNALS_FIELD_NUMBER: _ClassVar[int]
    TENDENCY_FIELD_NUMBER: _ClassVar[int]
    MIN_EVIDENCE_FIELD_NUMBER: _ClassVar[int]
    FOKUS_FIELD_NUMBER: _ClassVar[int]
    linguistik: Domain
    logika: Domain
    irisan: Domain
    kebiasaan: Domain
    signals: _containers.RepeatedCompositeFieldContainer[Signal]
    tendency: str
    min_evidence: int
    fokus: Domain
    def __init__(self, linguistik: _Optional[_Union[Domain, _Mapping]] = ..., logika: _Optional[_Union[Domain, _Mapping]] = ..., irisan: _Optional[_Union[Domain, _Mapping]] = ..., kebiasaan: _Optional[_Union[Domain, _Mapping]] = ..., signals: _Optional[_Iterable[_Union[Signal, _Mapping]]] = ..., tendency: _Optional[str] = ..., min_evidence: _Optional[int] = ..., fokus: _Optional[_Union[Domain, _Mapping]] = ...) -> None: ...

class Unfinished(_message.Message):
    __slots__ = ("a", "b", "answer", "duration_ms", "form", "section")
    A_FIELD_NUMBER: _ClassVar[int]
    B_FIELD_NUMBER: _ClassVar[int]
    ANSWER_FIELD_NUMBER: _ClassVar[int]
    DURATION_MS_FIELD_NUMBER: _ClassVar[int]
    FORM_FIELD_NUMBER: _ClassVar[int]
    SECTION_FIELD_NUMBER: _ClassVar[int]
    a: int
    b: int
    answer: int
    duration_ms: int
    form: str
    section: int
    def __init__(self, a: _Optional[int] = ..., b: _Optional[int] = ..., answer: _Optional[int] = ..., duration_ms: _Optional[int] = ..., form: _Optional[str] = ..., section: _Optional[int] = ...) -> None: ...

class Slowest(_message.Message):
    __slots__ = ("a", "b", "average_ms", "last_ms", "longest_ms")
    A_FIELD_NUMBER: _ClassVar[int]
    B_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_MS_FIELD_NUMBER: _ClassVar[int]
    LAST_MS_FIELD_NUMBER: _ClassVar[int]
    LONGEST_MS_FIELD_NUMBER: _ClassVar[int]
    a: int
    b: int
    average_ms: int
    last_ms: int
    longest_ms: int
    def __init__(self, a: _Optional[int] = ..., b: _Optional[int] = ..., average_ms: _Optional[int] = ..., last_ms: _Optional[int] = ..., longest_ms: _Optional[int] = ...) -> None: ...

class ArithmeticStageList(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedCompositeFieldContainer[ArithmeticStage]
    def __init__(self, values: _Optional[_Iterable[_Union[ArithmeticStage, _Mapping]]] = ...) -> None: ...

class ArithmeticStage(_message.Message):
    __slots__ = ("number", "section", "title", "example", "form", "status", "total", "mastered", "untried", "unfinished", "slowest", "slow_ms", "practice_count", "exam_count", "exam_best", "can_exam", "sections")
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    SECTION_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    EXAMPLE_FIELD_NUMBER: _ClassVar[int]
    FORM_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_FIELD_NUMBER: _ClassVar[int]
    MASTERED_FIELD_NUMBER: _ClassVar[int]
    UNTRIED_FIELD_NUMBER: _ClassVar[int]
    UNFINISHED_FIELD_NUMBER: _ClassVar[int]
    SLOWEST_FIELD_NUMBER: _ClassVar[int]
    SLOW_MS_FIELD_NUMBER: _ClassVar[int]
    PRACTICE_COUNT_FIELD_NUMBER: _ClassVar[int]
    EXAM_COUNT_FIELD_NUMBER: _ClassVar[int]
    EXAM_BEST_FIELD_NUMBER: _ClassVar[int]
    CAN_EXAM_FIELD_NUMBER: _ClassVar[int]
    SECTIONS_FIELD_NUMBER: _ClassVar[int]
    number: int
    section: int
    title: str
    example: _containers.RepeatedScalarFieldContainer[int]
    form: str
    status: str
    total: int
    mastered: int
    untried: int
    unfinished: _containers.RepeatedCompositeFieldContainer[Unfinished]
    slowest: _containers.RepeatedCompositeFieldContainer[Slowest]
    slow_ms: int
    practice_count: int
    exam_count: int
    exam_best: int
    can_exam: bool
    sections: ArithmeticStageList
    def __init__(self, number: _Optional[int] = ..., section: _Optional[int] = ..., title: _Optional[str] = ..., example: _Optional[_Iterable[int]] = ..., form: _Optional[str] = ..., status: _Optional[str] = ..., total: _Optional[int] = ..., mastered: _Optional[int] = ..., untried: _Optional[int] = ..., unfinished: _Optional[_Iterable[_Union[Unfinished, _Mapping]]] = ..., slowest: _Optional[_Iterable[_Union[Slowest, _Mapping]]] = ..., slow_ms: _Optional[int] = ..., practice_count: _Optional[int] = ..., exam_count: _Optional[int] = ..., exam_best: _Optional[int] = ..., can_exam: _Optional[bool] = ..., sections: _Optional[_Union[ArithmeticStageList, _Mapping]] = ...) -> None: ...

class Mistake(_message.Message):
    __slots__ = ("a", "b", "wrong", "tries", "answers")
    A_FIELD_NUMBER: _ClassVar[int]
    B_FIELD_NUMBER: _ClassVar[int]
    WRONG_FIELD_NUMBER: _ClassVar[int]
    TRIES_FIELD_NUMBER: _ClassVar[int]
    ANSWERS_FIELD_NUMBER: _ClassVar[int]
    a: int
    b: int
    wrong: int
    tries: int
    answers: _containers.RepeatedScalarFieldContainer[int]
    def __init__(self, a: _Optional[int] = ..., b: _Optional[int] = ..., wrong: _Optional[int] = ..., tries: _Optional[int] = ..., answers: _Optional[_Iterable[int]] = ...) -> None: ...

class Patterns(_message.Message):
    __slots__ = ("meleset_satu", "tanda_tertukar", "meleset_jauh")
    MELESET_SATU_FIELD_NUMBER: _ClassVar[int]
    TANDA_TERTUKAR_FIELD_NUMBER: _ClassVar[int]
    MELESET_JAUH_FIELD_NUMBER: _ClassVar[int]
    meleset_satu: int
    tanda_tertukar: int
    meleset_jauh: int
    def __init__(self, meleset_satu: _Optional[int] = ..., tanda_tertukar: _Optional[int] = ..., meleset_jauh: _Optional[int] = ...) -> None: ...

class Topic(_message.Message):
    __slots__ = ("id", "title", "stages", "mistakes", "patterns")
    ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    STAGES_FIELD_NUMBER: _ClassVar[int]
    MISTAKES_FIELD_NUMBER: _ClassVar[int]
    PATTERNS_FIELD_NUMBER: _ClassVar[int]
    id: str
    title: str
    stages: _containers.RepeatedCompositeFieldContainer[ArithmeticStage]
    mistakes: _containers.RepeatedCompositeFieldContainer[Mistake]
    patterns: Patterns
    def __init__(self, id: _Optional[str] = ..., title: _Optional[str] = ..., stages: _Optional[_Iterable[_Union[ArithmeticStage, _Mapping]]] = ..., mistakes: _Optional[_Iterable[_Union[Mistake, _Mapping]]] = ..., patterns: _Optional[_Union[Patterns, _Mapping]] = ...) -> None: ...

class ArithmeticProgress(_message.Message):
    __slots__ = ("topics",)
    TOPICS_FIELD_NUMBER: _ClassVar[int]
    topics: _containers.RepeatedCompositeFieldContainer[Topic]
    def __init__(self, topics: _Optional[_Iterable[_Union[Topic, _Mapping]]] = ...) -> None: ...

class ArithmeticQuestionsRequest(_message.Message):
    __slots__ = ("child_id", "topic", "number", "kind", "section")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    TOPIC_FIELD_NUMBER: _ClassVar[int]
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    SECTION_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    topic: str
    number: int
    kind: str
    section: int
    def __init__(self, child_id: _Optional[int] = ..., topic: _Optional[str] = ..., number: _Optional[int] = ..., kind: _Optional[str] = ..., section: _Optional[int] = ...) -> None: ...

class ArithmeticQuestion(_message.Message):
    __slots__ = ("a", "b", "form", "options")
    A_FIELD_NUMBER: _ClassVar[int]
    B_FIELD_NUMBER: _ClassVar[int]
    FORM_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    a: int
    b: int
    form: str
    options: _containers.RepeatedScalarFieldContainer[int]
    def __init__(self, a: _Optional[int] = ..., b: _Optional[int] = ..., form: _Optional[str] = ..., options: _Optional[_Iterable[int]] = ...) -> None: ...

class ArithmeticQuestions(_message.Message):
    __slots__ = ("title", "items", "slow_ms")
    TITLE_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    SLOW_MS_FIELD_NUMBER: _ClassVar[int]
    title: str
    items: _containers.RepeatedCompositeFieldContainer[ArithmeticQuestion]
    slow_ms: int
    def __init__(self, title: _Optional[str] = ..., items: _Optional[_Iterable[_Union[ArithmeticQuestion, _Mapping]]] = ..., slow_ms: _Optional[int] = ...) -> None: ...

class ArithmeticItem(_message.Message):
    __slots__ = ("a", "b", "answer", "duration_ms", "form")
    A_FIELD_NUMBER: _ClassVar[int]
    B_FIELD_NUMBER: _ClassVar[int]
    ANSWER_FIELD_NUMBER: _ClassVar[int]
    DURATION_MS_FIELD_NUMBER: _ClassVar[int]
    FORM_FIELD_NUMBER: _ClassVar[int]
    a: int
    b: int
    answer: int
    duration_ms: int
    form: str
    def __init__(self, a: _Optional[int] = ..., b: _Optional[int] = ..., answer: _Optional[int] = ..., duration_ms: _Optional[int] = ..., form: _Optional[str] = ...) -> None: ...

class ArithmeticAttempt(_message.Message):
    __slots__ = ("id", "topic", "stage", "section", "kind", "score", "passed", "created_at", "items")
    ID_FIELD_NUMBER: _ClassVar[int]
    TOPIC_FIELD_NUMBER: _ClassVar[int]
    STAGE_FIELD_NUMBER: _ClassVar[int]
    SECTION_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    SCORE_FIELD_NUMBER: _ClassVar[int]
    PASSED_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    id: int
    topic: str
    stage: int
    section: int
    kind: str
    score: int
    passed: bool
    created_at: str
    items: _containers.RepeatedCompositeFieldContainer[ArithmeticItem]
    def __init__(self, id: _Optional[int] = ..., topic: _Optional[str] = ..., stage: _Optional[int] = ..., section: _Optional[int] = ..., kind: _Optional[str] = ..., score: _Optional[int] = ..., passed: _Optional[bool] = ..., created_at: _Optional[str] = ..., items: _Optional[_Iterable[_Union[ArithmeticItem, _Mapping]]] = ...) -> None: ...

class ArithmeticAttemptList(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedCompositeFieldContainer[ArithmeticAttempt]
    def __init__(self, values: _Optional[_Iterable[_Union[ArithmeticAttempt, _Mapping]]] = ...) -> None: ...

class SaveArithmeticAttemptRequest(_message.Message):
    __slots__ = ("child_id", "topic", "stage", "section", "kind", "items")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    TOPIC_FIELD_NUMBER: _ClassVar[int]
    STAGE_FIELD_NUMBER: _ClassVar[int]
    SECTION_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    topic: str
    stage: int
    section: int
    kind: str
    items: _containers.RepeatedCompositeFieldContainer[ArithmeticItem]
    def __init__(self, child_id: _Optional[int] = ..., topic: _Optional[str] = ..., stage: _Optional[int] = ..., section: _Optional[int] = ..., kind: _Optional[str] = ..., items: _Optional[_Iterable[_Union[ArithmeticItem, _Mapping]]] = ...) -> None: ...

class ListArithmeticAttemptsRequest(_message.Message):
    __slots__ = ("child_id", "topic", "before", "limit")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    TOPIC_FIELD_NUMBER: _ClassVar[int]
    BEFORE_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    topic: str
    before: int
    limit: int
    def __init__(self, child_id: _Optional[int] = ..., topic: _Optional[str] = ..., before: _Optional[int] = ..., limit: _Optional[int] = ...) -> None: ...

class NextUnit(_message.Message):
    __slots__ = ("stage", "section")
    STAGE_FIELD_NUMBER: _ClassVar[int]
    SECTION_FIELD_NUMBER: _ClassVar[int]
    stage: int
    section: int
    def __init__(self, stage: _Optional[int] = ..., section: _Optional[int] = ...) -> None: ...

class ArithmeticSaved(_message.Message):
    __slots__ = ("attempt", "can_exam", "next", "next_stage")
    ATTEMPT_FIELD_NUMBER: _ClassVar[int]
    CAN_EXAM_FIELD_NUMBER: _ClassVar[int]
    NEXT_FIELD_NUMBER: _ClassVar[int]
    NEXT_STAGE_FIELD_NUMBER: _ClassVar[int]
    attempt: ArithmeticAttempt
    can_exam: bool
    next: NextUnit
    next_stage: int
    def __init__(self, attempt: _Optional[_Union[ArithmeticAttempt, _Mapping]] = ..., can_exam: _Optional[bool] = ..., next: _Optional[_Union[NextUnit, _Mapping]] = ..., next_stage: _Optional[int] = ...) -> None: ...

class SubjectSummary(_message.Message):
    __slots__ = ("id", "title", "total", "passed")
    ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    TOTAL_FIELD_NUMBER: _ClassVar[int]
    PASSED_FIELD_NUMBER: _ClassVar[int]
    id: str
    title: str
    total: int
    passed: int
    def __init__(self, id: _Optional[str] = ..., title: _Optional[str] = ..., total: _Optional[int] = ..., passed: _Optional[int] = ...) -> None: ...

class GradeSummary(_message.Message):
    __slots__ = ("grade", "subjects")
    GRADE_FIELD_NUMBER: _ClassVar[int]
    SUBJECTS_FIELD_NUMBER: _ClassVar[int]
    grade: int
    subjects: _containers.RepeatedCompositeFieldContainer[SubjectSummary]
    def __init__(self, grade: _Optional[int] = ..., subjects: _Optional[_Iterable[_Union[SubjectSummary, _Mapping]]] = ...) -> None: ...

class SchoolOverview(_message.Message):
    __slots__ = ("grades",)
    GRADES_FIELD_NUMBER: _ClassVar[int]
    grades: _containers.RepeatedCompositeFieldContainer[GradeSummary]
    def __init__(self, grades: _Optional[_Iterable[_Union[GradeSummary, _Mapping]]] = ...) -> None: ...

class SubjectRef(_message.Message):
    __slots__ = ("child_id", "grade", "subject")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    GRADE_FIELD_NUMBER: _ClassVar[int]
    SUBJECT_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    grade: int
    subject: str
    def __init__(self, child_id: _Optional[int] = ..., grade: _Optional[int] = ..., subject: _Optional[str] = ...) -> None: ...

class SkillState(_message.Message):
    __slots__ = ("title", "right", "total", "weak")
    TITLE_FIELD_NUMBER: _ClassVar[int]
    RIGHT_FIELD_NUMBER: _ClassVar[int]
    TOTAL_FIELD_NUMBER: _ClassVar[int]
    WEAK_FIELD_NUMBER: _ClassVar[int]
    title: str
    right: int
    total: int
    weak: bool
    def __init__(self, title: _Optional[str] = ..., right: _Optional[int] = ..., total: _Optional[int] = ..., weak: _Optional[bool] = ...) -> None: ...

class UnitState(_message.Message):
    __slots__ = ("number", "title", "goal", "intro", "tip", "status", "score", "band", "practice_count", "test_count", "can_test", "skills")
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    GOAL_FIELD_NUMBER: _ClassVar[int]
    INTRO_FIELD_NUMBER: _ClassVar[int]
    TIP_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    SCORE_FIELD_NUMBER: _ClassVar[int]
    BAND_FIELD_NUMBER: _ClassVar[int]
    PRACTICE_COUNT_FIELD_NUMBER: _ClassVar[int]
    TEST_COUNT_FIELD_NUMBER: _ClassVar[int]
    CAN_TEST_FIELD_NUMBER: _ClassVar[int]
    SKILLS_FIELD_NUMBER: _ClassVar[int]
    number: int
    title: str
    goal: str
    intro: str
    tip: str
    status: str
    score: int
    band: str
    practice_count: int
    test_count: int
    can_test: bool
    skills: _containers.RepeatedCompositeFieldContainer[SkillState]
    def __init__(self, number: _Optional[int] = ..., title: _Optional[str] = ..., goal: _Optional[str] = ..., intro: _Optional[str] = ..., tip: _Optional[str] = ..., status: _Optional[str] = ..., score: _Optional[int] = ..., band: _Optional[str] = ..., practice_count: _Optional[int] = ..., test_count: _Optional[int] = ..., can_test: _Optional[bool] = ..., skills: _Optional[_Iterable[_Union[SkillState, _Mapping]]] = ...) -> None: ...

class SemesterState(_message.Message):
    __slots__ = ("number", "first_unit", "last_unit", "can_test", "test_count", "test_score", "score", "band")
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    FIRST_UNIT_FIELD_NUMBER: _ClassVar[int]
    LAST_UNIT_FIELD_NUMBER: _ClassVar[int]
    CAN_TEST_FIELD_NUMBER: _ClassVar[int]
    TEST_COUNT_FIELD_NUMBER: _ClassVar[int]
    TEST_SCORE_FIELD_NUMBER: _ClassVar[int]
    SCORE_FIELD_NUMBER: _ClassVar[int]
    BAND_FIELD_NUMBER: _ClassVar[int]
    number: int
    first_unit: int
    last_unit: int
    can_test: bool
    test_count: int
    test_score: int
    score: int
    band: str
    def __init__(self, number: _Optional[int] = ..., first_unit: _Optional[int] = ..., last_unit: _Optional[int] = ..., can_test: _Optional[bool] = ..., test_count: _Optional[int] = ..., test_score: _Optional[int] = ..., score: _Optional[int] = ..., band: _Optional[str] = ...) -> None: ...

class SchoolMistake(_message.Message):
    __slots__ = ("unit", "prompt", "picture", "answer", "right_answer")
    UNIT_FIELD_NUMBER: _ClassVar[int]
    PROMPT_FIELD_NUMBER: _ClassVar[int]
    PICTURE_FIELD_NUMBER: _ClassVar[int]
    ANSWER_FIELD_NUMBER: _ClassVar[int]
    RIGHT_ANSWER_FIELD_NUMBER: _ClassVar[int]
    unit: int
    prompt: str
    picture: str
    answer: str
    right_answer: str
    def __init__(self, unit: _Optional[int] = ..., prompt: _Optional[str] = ..., picture: _Optional[str] = ..., answer: _Optional[str] = ..., right_answer: _Optional[str] = ...) -> None: ...

class SchoolSubject(_message.Message):
    __slots__ = ("grade", "subject", "title", "units", "semesters", "mistakes")
    GRADE_FIELD_NUMBER: _ClassVar[int]
    SUBJECT_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    UNITS_FIELD_NUMBER: _ClassVar[int]
    SEMESTERS_FIELD_NUMBER: _ClassVar[int]
    MISTAKES_FIELD_NUMBER: _ClassVar[int]
    grade: int
    subject: str
    title: str
    units: _containers.RepeatedCompositeFieldContainer[UnitState]
    semesters: _containers.RepeatedCompositeFieldContainer[SemesterState]
    mistakes: _containers.RepeatedCompositeFieldContainer[SchoolMistake]
    def __init__(self, grade: _Optional[int] = ..., subject: _Optional[str] = ..., title: _Optional[str] = ..., units: _Optional[_Iterable[_Union[UnitState, _Mapping]]] = ..., semesters: _Optional[_Iterable[_Union[SemesterState, _Mapping]]] = ..., mistakes: _Optional[_Iterable[_Union[SchoolMistake, _Mapping]]] = ...) -> None: ...

class SchoolQuestionsRequest(_message.Message):
    __slots__ = ("child_id", "grade", "subject", "kind", "number")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    GRADE_FIELD_NUMBER: _ClassVar[int]
    SUBJECT_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    grade: int
    subject: str
    kind: str
    number: int
    def __init__(self, child_id: _Optional[int] = ..., grade: _Optional[int] = ..., subject: _Optional[str] = ..., kind: _Optional[str] = ..., number: _Optional[int] = ...) -> None: ...

class SchoolQuestion(_message.Message):
    __slots__ = ("id", "unit", "skill", "prompt", "picture", "passage", "options", "answer")
    ID_FIELD_NUMBER: _ClassVar[int]
    UNIT_FIELD_NUMBER: _ClassVar[int]
    SKILL_FIELD_NUMBER: _ClassVar[int]
    PROMPT_FIELD_NUMBER: _ClassVar[int]
    PICTURE_FIELD_NUMBER: _ClassVar[int]
    PASSAGE_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    ANSWER_FIELD_NUMBER: _ClassVar[int]
    id: str
    unit: int
    skill: int
    prompt: str
    picture: str
    passage: str
    options: _containers.RepeatedScalarFieldContainer[str]
    answer: str
    def __init__(self, id: _Optional[str] = ..., unit: _Optional[int] = ..., skill: _Optional[int] = ..., prompt: _Optional[str] = ..., picture: _Optional[str] = ..., passage: _Optional[str] = ..., options: _Optional[_Iterable[str]] = ..., answer: _Optional[str] = ...) -> None: ...

class SchoolQuestions(_message.Message):
    __slots__ = ("title", "intro", "items")
    TITLE_FIELD_NUMBER: _ClassVar[int]
    INTRO_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    title: str
    intro: str
    items: _containers.RepeatedCompositeFieldContainer[SchoolQuestion]
    def __init__(self, title: _Optional[str] = ..., intro: _Optional[str] = ..., items: _Optional[_Iterable[_Union[SchoolQuestion, _Mapping]]] = ...) -> None: ...

class SchoolItemOut(_message.Message):
    __slots__ = ("unit", "prompt", "picture", "answer", "right_answer", "duration_ms")
    UNIT_FIELD_NUMBER: _ClassVar[int]
    PROMPT_FIELD_NUMBER: _ClassVar[int]
    PICTURE_FIELD_NUMBER: _ClassVar[int]
    ANSWER_FIELD_NUMBER: _ClassVar[int]
    RIGHT_ANSWER_FIELD_NUMBER: _ClassVar[int]
    DURATION_MS_FIELD_NUMBER: _ClassVar[int]
    unit: int
    prompt: str
    picture: str
    answer: str
    right_answer: str
    duration_ms: int
    def __init__(self, unit: _Optional[int] = ..., prompt: _Optional[str] = ..., picture: _Optional[str] = ..., answer: _Optional[str] = ..., right_answer: _Optional[str] = ..., duration_ms: _Optional[int] = ...) -> None: ...

class SchoolAttempt(_message.Message):
    __slots__ = ("id", "grade", "subject", "kind", "number", "score", "passed", "created_at", "items")
    ID_FIELD_NUMBER: _ClassVar[int]
    GRADE_FIELD_NUMBER: _ClassVar[int]
    SUBJECT_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    SCORE_FIELD_NUMBER: _ClassVar[int]
    PASSED_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    id: int
    grade: int
    subject: str
    kind: str
    number: int
    score: int
    passed: bool
    created_at: str
    items: _containers.RepeatedCompositeFieldContainer[SchoolItemOut]
    def __init__(self, id: _Optional[int] = ..., grade: _Optional[int] = ..., subject: _Optional[str] = ..., kind: _Optional[str] = ..., number: _Optional[int] = ..., score: _Optional[int] = ..., passed: _Optional[bool] = ..., created_at: _Optional[str] = ..., items: _Optional[_Iterable[_Union[SchoolItemOut, _Mapping]]] = ...) -> None: ...

class SchoolAttemptList(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedCompositeFieldContainer[SchoolAttempt]
    def __init__(self, values: _Optional[_Iterable[_Union[SchoolAttempt, _Mapping]]] = ...) -> None: ...

class ListSchoolAttemptsRequest(_message.Message):
    __slots__ = ("child_id", "grade", "subject", "before", "limit")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    GRADE_FIELD_NUMBER: _ClassVar[int]
    SUBJECT_FIELD_NUMBER: _ClassVar[int]
    BEFORE_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    grade: int
    subject: str
    before: int
    limit: int
    def __init__(self, child_id: _Optional[int] = ..., grade: _Optional[int] = ..., subject: _Optional[str] = ..., before: _Optional[int] = ..., limit: _Optional[int] = ...) -> None: ...

class SchoolItemIn(_message.Message):
    __slots__ = ("id", "answer", "duration_ms")
    ID_FIELD_NUMBER: _ClassVar[int]
    ANSWER_FIELD_NUMBER: _ClassVar[int]
    DURATION_MS_FIELD_NUMBER: _ClassVar[int]
    id: str
    answer: str
    duration_ms: int
    def __init__(self, id: _Optional[str] = ..., answer: _Optional[str] = ..., duration_ms: _Optional[int] = ...) -> None: ...

class SaveSchoolAttemptRequest(_message.Message):
    __slots__ = ("child_id", "grade", "subject", "kind", "number", "items")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    GRADE_FIELD_NUMBER: _ClassVar[int]
    SUBJECT_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    grade: int
    subject: str
    kind: str
    number: int
    items: _containers.RepeatedCompositeFieldContainer[SchoolItemIn]
    def __init__(self, child_id: _Optional[int] = ..., grade: _Optional[int] = ..., subject: _Optional[str] = ..., kind: _Optional[str] = ..., number: _Optional[int] = ..., items: _Optional[_Iterable[_Union[SchoolItemIn, _Mapping]]] = ...) -> None: ...

class SchoolSaved(_message.Message):
    __slots__ = ("attempt", "band", "weak", "can_test", "next_unit", "open_semester")
    ATTEMPT_FIELD_NUMBER: _ClassVar[int]
    BAND_FIELD_NUMBER: _ClassVar[int]
    WEAK_FIELD_NUMBER: _ClassVar[int]
    CAN_TEST_FIELD_NUMBER: _ClassVar[int]
    NEXT_UNIT_FIELD_NUMBER: _ClassVar[int]
    OPEN_SEMESTER_FIELD_NUMBER: _ClassVar[int]
    attempt: SchoolAttempt
    band: str
    weak: _containers.RepeatedScalarFieldContainer[str]
    can_test: bool
    next_unit: int
    open_semester: int
    def __init__(self, attempt: _Optional[_Union[SchoolAttempt, _Mapping]] = ..., band: _Optional[str] = ..., weak: _Optional[_Iterable[str]] = ..., can_test: _Optional[bool] = ..., next_unit: _Optional[int] = ..., open_semester: _Optional[int] = ...) -> None: ...

class PatternQuestion(_message.Message):
    __slots__ = ("items", "options", "answer")
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    ANSWER_FIELD_NUMBER: _ClassVar[int]
    items: _containers.RepeatedCompositeFieldContainer[ScalarValue]
    options: _containers.RepeatedCompositeFieldContainer[ScalarValue]
    answer: ScalarValue
    def __init__(self, items: _Optional[_Iterable[_Union[ScalarValue, _Mapping]]] = ..., options: _Optional[_Iterable[_Union[ScalarValue, _Mapping]]] = ..., answer: _Optional[_Union[ScalarValue, _Mapping]] = ...) -> None: ...

class PatternQuestionList(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedCompositeFieldContainer[PatternQuestion]
    def __init__(self, values: _Optional[_Iterable[_Union[PatternQuestion, _Mapping]]] = ...) -> None: ...

class WordList(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedCompositeFieldContainer[StringList]
    def __init__(self, values: _Optional[_Iterable[_Union[StringList, _Mapping]]] = ...) -> None: ...

class FocusItem(_message.Message):
    __slots__ = ("hole", "shown", "ms")
    HOLE_FIELD_NUMBER: _ClassVar[int]
    SHOWN_FIELD_NUMBER: _ClassVar[int]
    MS_FIELD_NUMBER: _ClassVar[int]
    hole: int
    shown: str
    ms: int
    def __init__(self, hole: _Optional[int] = ..., shown: _Optional[str] = ..., ms: _Optional[int] = ...) -> None: ...

class FocusItemList(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedCompositeFieldContainer[FocusItem]
    def __init__(self, values: _Optional[_Iterable[_Union[FocusItem, _Mapping]]] = ...) -> None: ...

class FocusDetail(_message.Message):
    __slots__ = ("hits", "misses", "false_taps", "rt_ms", "rt_sd_ms")
    HITS_FIELD_NUMBER: _ClassVar[int]
    MISSES_FIELD_NUMBER: _ClassVar[int]
    FALSE_TAPS_FIELD_NUMBER: _ClassVar[int]
    RT_MS_FIELD_NUMBER: _ClassVar[int]
    RT_SD_MS_FIELD_NUMBER: _ClassVar[int]
    hits: int
    misses: int
    false_taps: int
    rt_ms: int
    rt_sd_ms: int
    def __init__(self, hits: _Optional[int] = ..., misses: _Optional[int] = ..., false_taps: _Optional[int] = ..., rt_ms: _Optional[int] = ..., rt_sd_ms: _Optional[int] = ...) -> None: ...

class GameLevel(_message.Message):
    __slots__ = ("number", "questions", "grid", "hint", "par", "words", "cards", "rule", "target", "focus")
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    QUESTIONS_FIELD_NUMBER: _ClassVar[int]
    GRID_FIELD_NUMBER: _ClassVar[int]
    HINT_FIELD_NUMBER: _ClassVar[int]
    PAR_FIELD_NUMBER: _ClassVar[int]
    WORDS_FIELD_NUMBER: _ClassVar[int]
    CARDS_FIELD_NUMBER: _ClassVar[int]
    RULE_FIELD_NUMBER: _ClassVar[int]
    TARGET_FIELD_NUMBER: _ClassVar[int]
    FOCUS_FIELD_NUMBER: _ClassVar[int]
    number: int
    questions: PatternQuestionList
    grid: StringList
    hint: str
    par: int
    words: WordList
    cards: WordList
    rule: str
    target: str
    focus: FocusItemList
    def __init__(self, number: _Optional[int] = ..., questions: _Optional[_Union[PatternQuestionList, _Mapping]] = ..., grid: _Optional[_Union[StringList, _Mapping]] = ..., hint: _Optional[str] = ..., par: _Optional[int] = ..., words: _Optional[_Union[WordList, _Mapping]] = ..., cards: _Optional[_Union[WordList, _Mapping]] = ..., rule: _Optional[str] = ..., target: _Optional[str] = ..., focus: _Optional[_Union[FocusItemList, _Mapping]] = ...) -> None: ...

class Chapter(_message.Message):
    __slots__ = ("title", "about", "levels")
    TITLE_FIELD_NUMBER: _ClassVar[int]
    ABOUT_FIELD_NUMBER: _ClassVar[int]
    LEVELS_FIELD_NUMBER: _ClassVar[int]
    title: str
    about: str
    levels: _containers.RepeatedCompositeFieldContainer[GameLevel]
    def __init__(self, title: _Optional[str] = ..., about: _Optional[str] = ..., levels: _Optional[_Iterable[_Union[GameLevel, _Mapping]]] = ...) -> None: ...

class Game(_message.Message):
    __slots__ = ("id", "title", "about", "goal", "how", "benefit", "example", "chapters", "best", "unlocked")
    class BestEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: int
        value: int
        def __init__(self, key: _Optional[int] = ..., value: _Optional[int] = ...) -> None: ...
    ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    ABOUT_FIELD_NUMBER: _ClassVar[int]
    GOAL_FIELD_NUMBER: _ClassVar[int]
    HOW_FIELD_NUMBER: _ClassVar[int]
    BENEFIT_FIELD_NUMBER: _ClassVar[int]
    EXAMPLE_FIELD_NUMBER: _ClassVar[int]
    CHAPTERS_FIELD_NUMBER: _ClassVar[int]
    BEST_FIELD_NUMBER: _ClassVar[int]
    UNLOCKED_FIELD_NUMBER: _ClassVar[int]
    id: str
    title: str
    about: str
    goal: str
    how: _containers.RepeatedCompositeFieldContainer[StringList]
    benefit: str
    example: str
    chapters: _containers.RepeatedCompositeFieldContainer[Chapter]
    best: _containers.ScalarMap[int, int]
    unlocked: int
    def __init__(self, id: _Optional[str] = ..., title: _Optional[str] = ..., about: _Optional[str] = ..., goal: _Optional[str] = ..., how: _Optional[_Iterable[_Union[StringList, _Mapping]]] = ..., benefit: _Optional[str] = ..., example: _Optional[str] = ..., chapters: _Optional[_Iterable[_Union[Chapter, _Mapping]]] = ..., best: _Optional[_Mapping[int, int]] = ..., unlocked: _Optional[int] = ...) -> None: ...

class Games(_message.Message):
    __slots__ = ("games",)
    GAMES_FIELD_NUMBER: _ClassVar[int]
    games: _containers.RepeatedCompositeFieldContainer[Game]
    def __init__(self, games: _Optional[_Iterable[_Union[Game, _Mapping]]] = ...) -> None: ...

class SaveGameResultRequest(_message.Message):
    __slots__ = ("child_id", "game", "level", "moves", "answers", "duration_ms", "first_ms")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    GAME_FIELD_NUMBER: _ClassVar[int]
    LEVEL_FIELD_NUMBER: _ClassVar[int]
    MOVES_FIELD_NUMBER: _ClassVar[int]
    ANSWERS_FIELD_NUMBER: _ClassVar[int]
    DURATION_MS_FIELD_NUMBER: _ClassVar[int]
    FIRST_MS_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    game: str
    level: int
    moves: StringList
    answers: StringList
    duration_ms: int
    first_ms: int
    def __init__(self, child_id: _Optional[int] = ..., game: _Optional[str] = ..., level: _Optional[int] = ..., moves: _Optional[_Union[StringList, _Mapping]] = ..., answers: _Optional[_Union[StringList, _Mapping]] = ..., duration_ms: _Optional[int] = ..., first_ms: _Optional[int] = ...) -> None: ...

class GameSaved(_message.Message):
    __slots__ = ("stars", "best", "next_level", "unlocked", "steps", "par", "mistakes", "detail")
    STARS_FIELD_NUMBER: _ClassVar[int]
    BEST_FIELD_NUMBER: _ClassVar[int]
    NEXT_LEVEL_FIELD_NUMBER: _ClassVar[int]
    UNLOCKED_FIELD_NUMBER: _ClassVar[int]
    STEPS_FIELD_NUMBER: _ClassVar[int]
    PAR_FIELD_NUMBER: _ClassVar[int]
    MISTAKES_FIELD_NUMBER: _ClassVar[int]
    DETAIL_FIELD_NUMBER: _ClassVar[int]
    stars: int
    best: int
    next_level: int
    unlocked: int
    steps: int
    par: int
    mistakes: int
    detail: FocusDetail
    def __init__(self, stars: _Optional[int] = ..., best: _Optional[int] = ..., next_level: _Optional[int] = ..., unlocked: _Optional[int] = ..., steps: _Optional[int] = ..., par: _Optional[int] = ..., mistakes: _Optional[int] = ..., detail: _Optional[_Union[FocusDetail, _Mapping]] = ...) -> None: ...

class ListGameResultsRequest(_message.Message):
    __slots__ = ("child_id", "game", "limit")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    GAME_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    game: str
    limit: int
    def __init__(self, child_id: _Optional[int] = ..., game: _Optional[str] = ..., limit: _Optional[int] = ...) -> None: ...

class GameResultRow(_message.Message):
    __slots__ = ("game", "level", "steps", "par", "mistakes", "duration_ms", "first_ms", "stars", "created_at", "detail")
    GAME_FIELD_NUMBER: _ClassVar[int]
    LEVEL_FIELD_NUMBER: _ClassVar[int]
    STEPS_FIELD_NUMBER: _ClassVar[int]
    PAR_FIELD_NUMBER: _ClassVar[int]
    MISTAKES_FIELD_NUMBER: _ClassVar[int]
    DURATION_MS_FIELD_NUMBER: _ClassVar[int]
    FIRST_MS_FIELD_NUMBER: _ClassVar[int]
    STARS_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    DETAIL_FIELD_NUMBER: _ClassVar[int]
    game: str
    level: int
    steps: int
    par: int
    mistakes: int
    duration_ms: int
    first_ms: int
    stars: int
    created_at: str
    detail: FocusDetail
    def __init__(self, game: _Optional[str] = ..., level: _Optional[int] = ..., steps: _Optional[int] = ..., par: _Optional[int] = ..., mistakes: _Optional[int] = ..., duration_ms: _Optional[int] = ..., first_ms: _Optional[int] = ..., stars: _Optional[int] = ..., created_at: _Optional[str] = ..., detail: _Optional[_Union[FocusDetail, _Mapping]] = ...) -> None: ...

class GameResultList(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedCompositeFieldContainer[GameResultRow]
    def __init__(self, values: _Optional[_Iterable[_Union[GameResultRow, _Mapping]]] = ...) -> None: ...

class PuzzleTally(_message.Message):
    __slots__ = ("type", "right", "total")
    TYPE_FIELD_NUMBER: _ClassVar[int]
    RIGHT_FIELD_NUMBER: _ClassVar[int]
    TOTAL_FIELD_NUMBER: _ClassVar[int]
    type: str
    right: int
    total: int
    def __init__(self, type: _Optional[str] = ..., right: _Optional[int] = ..., total: _Optional[int] = ...) -> None: ...

class FamilyGame(_message.Message):
    __slots__ = ("game", "opponent", "level", "result", "rank", "players", "puzzles", "moves", "captured", "lost", "hints", "undos", "duration_ms", "think_ms", "created_at", "choices", "good_choices")
    GAME_FIELD_NUMBER: _ClassVar[int]
    OPPONENT_FIELD_NUMBER: _ClassVar[int]
    LEVEL_FIELD_NUMBER: _ClassVar[int]
    RESULT_FIELD_NUMBER: _ClassVar[int]
    RANK_FIELD_NUMBER: _ClassVar[int]
    PLAYERS_FIELD_NUMBER: _ClassVar[int]
    PUZZLES_FIELD_NUMBER: _ClassVar[int]
    MOVES_FIELD_NUMBER: _ClassVar[int]
    CAPTURED_FIELD_NUMBER: _ClassVar[int]
    LOST_FIELD_NUMBER: _ClassVar[int]
    HINTS_FIELD_NUMBER: _ClassVar[int]
    UNDOS_FIELD_NUMBER: _ClassVar[int]
    DURATION_MS_FIELD_NUMBER: _ClassVar[int]
    THINK_MS_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    CHOICES_FIELD_NUMBER: _ClassVar[int]
    GOOD_CHOICES_FIELD_NUMBER: _ClassVar[int]
    game: str
    opponent: str
    level: str
    result: str
    rank: int
    players: int
    puzzles: _containers.RepeatedCompositeFieldContainer[PuzzleTally]
    moves: int
    captured: int
    lost: int
    hints: int
    undos: int
    duration_ms: int
    think_ms: int
    created_at: str
    choices: int
    good_choices: int
    def __init__(self, game: _Optional[str] = ..., opponent: _Optional[str] = ..., level: _Optional[str] = ..., result: _Optional[str] = ..., rank: _Optional[int] = ..., players: _Optional[int] = ..., puzzles: _Optional[_Iterable[_Union[PuzzleTally, _Mapping]]] = ..., moves: _Optional[int] = ..., captured: _Optional[int] = ..., lost: _Optional[int] = ..., hints: _Optional[int] = ..., undos: _Optional[int] = ..., duration_ms: _Optional[int] = ..., think_ms: _Optional[int] = ..., created_at: _Optional[str] = ..., choices: _Optional[int] = ..., good_choices: _Optional[int] = ...) -> None: ...

class SaveFamilyGameRequest(_message.Message):
    __slots__ = ("child_id", "result")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    RESULT_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    result: FamilyGame
    def __init__(self, child_id: _Optional[int] = ..., result: _Optional[_Union[FamilyGame, _Mapping]] = ...) -> None: ...

class ListFamilyGamesRequest(_message.Message):
    __slots__ = ("child_id", "game", "limit")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    GAME_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    game: str
    limit: int
    def __init__(self, child_id: _Optional[int] = ..., game: _Optional[str] = ..., limit: _Optional[int] = ...) -> None: ...

class FamilyGameList(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedCompositeFieldContainer[FamilyGame]
    def __init__(self, values: _Optional[_Iterable[_Union[FamilyGame, _Mapping]]] = ...) -> None: ...

class CalendarRequest(_message.Message):
    __slots__ = ("child_id", "month")
    CHILD_ID_FIELD_NUMBER: _ClassVar[int]
    MONTH_FIELD_NUMBER: _ClassVar[int]
    child_id: int
    month: str
    def __init__(self, child_id: _Optional[int] = ..., month: _Optional[str] = ...) -> None: ...

class CalendarDay(_message.Message):
    __slots__ = ("date", "learn_ms", "play_ms", "learn_count", "play_count")
    DATE_FIELD_NUMBER: _ClassVar[int]
    LEARN_MS_FIELD_NUMBER: _ClassVar[int]
    PLAY_MS_FIELD_NUMBER: _ClassVar[int]
    LEARN_COUNT_FIELD_NUMBER: _ClassVar[int]
    PLAY_COUNT_FIELD_NUMBER: _ClassVar[int]
    date: str
    learn_ms: int
    play_ms: int
    learn_count: int
    play_count: int
    def __init__(self, date: _Optional[str] = ..., learn_ms: _Optional[int] = ..., play_ms: _Optional[int] = ..., learn_count: _Optional[int] = ..., play_count: _Optional[int] = ...) -> None: ...

class Calendar(_message.Message):
    __slots__ = ("month", "today", "first_month", "days")
    MONTH_FIELD_NUMBER: _ClassVar[int]
    TODAY_FIELD_NUMBER: _ClassVar[int]
    FIRST_MONTH_FIELD_NUMBER: _ClassVar[int]
    DAYS_FIELD_NUMBER: _ClassVar[int]
    month: str
    today: str
    first_month: str
    days: _containers.RepeatedCompositeFieldContainer[CalendarDay]
    def __init__(self, month: _Optional[str] = ..., today: _Optional[str] = ..., first_month: _Optional[str] = ..., days: _Optional[_Iterable[_Union[CalendarDay, _Mapping]]] = ...) -> None: ...
