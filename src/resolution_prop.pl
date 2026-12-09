:- module(resolution_prop, [prove_propositional/4]).

:- use_module(parser).

prove_propositional(FilePath, Result, OpsCount, Trace) :-
    parse_kb_file(FilePath, RawClauses),
    preprocess_clauses(RawClauses, Clauses),
    length(Clauses, MaxId),
    prop_loop(Clauses, MaxId, [], 0, OpsCount, Result, Trace).

preprocess_clauses(RawClauses, IndexedClauses) :-
    findall(SortedClause,
        (member(RawClause, RawClauses), sort(RawClause, SortedClause), \+ is_tautology(SortedClause)),
        NonTautologies),
    drop_subsumed(NonTautologies, NonSubsumed),
    drop_pure(NonSubsumed, FilteredClauses),
    index_clauses(FilteredClauses, 1, IndexedClauses).

drop_pure(Clauses, KeptClauses) :-
    findall(Clause,
        (   member(Clause, Clauses),
            forall(member(Lit, Clause),
                (   opposite_lit(Lit, OppositeLit),
                    member(OtherClause, Clauses), memberchk(OppositeLit, OtherClause)
                ))
        ),
        FilteredClauses),
    ( FilteredClauses == Clauses -> KeptClauses = Clauses ; drop_pure(FilteredClauses, KeptClauses) ).

is_tautology(Clause) :-
    member(pos(Atom), Clause), member(neg(Atom), Clause), !.

drop_subsumed([], []).
drop_subsumed([Clause | RestClauses], FilteredClauses) :-
    drop_subsumed(RestClauses, KeptRest),
    (   member(OtherClause, KeptRest), subset(OtherClause, Clause) -> FilteredClauses = KeptRest
    ;   FilteredClauses = [Clause | KeptRest]
    ).

index_clauses([], _, []).
index_clauses([Clause | RestClauses], Id, [clause(Id, Clause) | RestIndexed]) :-
    NextId is Id + 1,
    index_clauses(RestClauses, NextId, RestIndexed).

prop_loop(Clauses, MaxId, History, OpsSoFar, TotalOps, Result, Trace) :-
    pick_shortest_pair(Clauses, History, Id1, Id2, Clause1, Clause2, Pivot), !,
    resolve_on_pivot(Clause1, Clause2, Pivot, Resolvent),
    NextOps is OpsSoFar + 1,
    NextHistory = [resolved(Id1, Id2, Pivot) | History],
    Step = step(NextOps, Resolvent, resolved(Id1, Id2, Pivot)),
    (   Resolvent == [] ->
        TotalOps = NextOps, Result = refutation_success, Trace = [Step]
    ;   (is_tautology(Resolvent) ; subsumed_by_any(Resolvent, Clauses)) ->
        prop_loop(Clauses, MaxId, NextHistory, NextOps, TotalOps, Result, Trace)
    ;   findall(clause(ExistingId, ExistingClause),
            (member(clause(ExistingId, ExistingClause), Clauses), \+ subset(Resolvent, ExistingClause)),
            Surviving),
        NewId is MaxId + 1,
        prop_loop([clause(NewId, Resolvent) | Surviving], NewId, NextHistory, NextOps, TotalOps, Result, RestTrace),
        Trace = [Step | RestTrace]
    ).
prop_loop(_, _, _, OpsSoFar, OpsSoFar, refutation_failure, []).

pick_shortest_pair(Clauses, History, Id1, Id2, Clause1, Clause2, Pivot) :-
    findall(pair(CombinedLen, IdA, IdB, LitsA, LitsB, Lit),
        (   member(clause(IdA, LitsA), Clauses), member(clause(IdB, LitsB), Clauses), IdA < IdB,
            member(Lit, LitsA), opposite_lit(Lit, OppositeLit), member(OppositeLit, LitsB),
            \+ member(resolved(IdA, IdB, Lit), History),
            length(LitsA, LenA), length(LitsB, LenB), CombinedLen is LenA + LenB
        ),
        Candidates),
    Candidates \== [],
    sort(1, @=<, Candidates, [pair(_, Id1, Id2, Clause1, Clause2, Pivot) | _]).

resolve_on_pivot(Clause1, Clause2, Pivot, Resolvent) :-
    opposite_lit(Pivot, OppositePivot),
    delete(Clause1, Pivot, RestLits1), delete(Clause2, OppositePivot, RestLits2),
    append(RestLits1, RestLits2, CombinedLits),
    sort(CombinedLits, Resolvent).

opposite_lit(pos(Atom), neg(Atom)).
opposite_lit(neg(Atom), pos(Atom)).

subsumed_by_any(Resolvent, Clauses) :-
    member(clause(_, ExistingClause), Clauses), subset(ExistingClause, Resolvent), !.
