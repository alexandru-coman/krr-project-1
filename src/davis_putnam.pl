:- module(davis_putnam, [solve_dp/5]).

:- use_module(parser).

solve_dp(FilePath, Strategy, Result, ModelFormatted, OpsCount) :-
    parse_kb_file(FilePath, RawClauses),
    maplist(sort, RawClauses, Clauses),
    dp_solve(Clauses, Strategy, Outcome, Model, 0, OpsCount),
    (   Outcome == sat ->
        Result = 'YES',
        format_solution(Model, ModelFormatted)
    ;   Result = 'NOT',
        ModelFormatted = '{}'
    ).

dp_solve([], _, sat, [], Ops, Ops) :- !.
dp_solve(Clauses, _, unsat, [], Ops, Ops) :-
    member([], Clauses), !.
dp_solve(Clauses, Strategy, Outcome, Model, OpsIn, OpsOut) :-
    pick_atom(Clauses, Strategy, Atom),
    Ops1 is OpsIn + 1,
    bullet_op(Clauses, pos(Atom), PosReduced),
    dp_solve(PosReduced, Strategy, PosOutcome, PosModel, Ops1, OpsMid),
    (   PosOutcome == sat ->
        Outcome = sat,
        Model = [assign(Atom, true) | PosModel],
        OpsOut = OpsMid
    ;   Ops2 is OpsMid + 1,
        bullet_op(Clauses, neg(Atom), NegReduced),
        dp_solve(NegReduced, Strategy, Outcome, NegModel, Ops2, OpsOut),
        (   Outcome == sat ->
            Model = [assign(Atom, false) | NegModel]
        ;   Model = []
        )
    ).

bullet_op(Clauses, Lit, Reduced) :-
    opposite_lit(Lit, OppLit),
    findall(Filtered,
        (member(Clause, Clauses), \+ member(Lit, Clause), delete(Clause, OppLit, Filtered)),
        Reduced).

pick_atom(Clauses, shortest, Atom) :-
    findall(Len-Clause, (member(Clause, Clauses), length(Clause, Len)), Keyed),
    keysort(Keyed, [_-Shortest | _]),
    Shortest = [Lit | _],
    lit_atom(Lit, Atom), !.
pick_atom(Clauses, most_balanced, Atom) :-
    collect_all_atoms(Clauses, Atoms),
    findall(score(Diff, NegTotal, AtomCand),
        (   member(AtomCand, Atoms),
            findall(1, (member(C, Clauses), member(pos(AtomCand), C)), PosHits),
            findall(1, (member(C, Clauses), member(neg(AtomCand), C)), NegHits),
            length(PosHits, PosCount),
            length(NegHits, NegCount),
            Diff is abs(PosCount - NegCount),
            NegTotal is -(PosCount + NegCount)
        ),
        Scored),
    sort(0, @=<, Scored, [score(_, _, Atom) | _]), !.

collect_all_atoms(Clauses, UniqueAtoms) :-
    findall(Atom, (member(C, Clauses), member(Lit, C), lit_atom(Lit, Atom)), RawAtoms),
    sort(RawAtoms, UniqueAtoms).

lit_atom(pos(Atom), Atom).
lit_atom(neg(Atom), Atom).

opposite_lit(pos(Atom), neg(Atom)).
opposite_lit(neg(Atom), pos(Atom)).

atom_label(var(Name), Name) :- !.
atom_label(Atom, Atom).

format_solution(Model, Formatted) :-
    sort(Model, Sorted),
    findall(Entry,
        (member(assign(A, V), Sorted), atom_label(A, Label), format(string(Entry), "~w/~w", [Label, V])),
        Entries),
    atomic_list_concat(Entries, '; ', Inner),
    format(string(Formatted), "{~w}", [Inner]).
