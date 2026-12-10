:- module(resolution_fol, [prove_fol/4]).

:- use_module(parser).

prove_fol(FilePath, Result, OpsCount, Trace) :-
    parse_kb_file(FilePath, RawClauses),
    findall(RawClause, (member(RawClause, RawClauses), \+ is_tautology(RawClause)), NonTautologies),
    index_and_convert_clauses(NonTautologies, 1, IndexedClauses),
    length(IndexedClauses, MaxId), drop_pure(IndexedClauses, Clauses),
    fol_loop(Clauses, MaxId, [], 0, OpsCount, Result, Trace).

drop_pure(Clauses, KeptClauses) :-
    findall(clause(Id, Lits),
        (   member(clause(Id, Lits), Clauses),
            forall(member(Lit, Lits),
                (   member(clause(_, OtherLits), Clauses), copy_term(OtherLits, FreshOther),
                    member(OtherLit, FreshOther), opposite_atoms(Lit, OtherLit, Atom1, Atom2),
                    \+ \+ unify_with_occurs_check(Atom1, Atom2)
                ))
        ),
        FilteredClauses),
    (   length(FilteredClauses, Count), length(Clauses, Count) -> KeptClauses = Clauses
    ;   drop_pure(FilteredClauses, KeptClauses)
    ).

is_tautology(Clause) :-
    member(pos(PosAtom), Clause), member(neg(NegAtom), Clause), PosAtom == NegAtom, !.

index_and_convert_clauses([], _, []).
index_and_convert_clauses([RawClause | RestRaw], Id, [clause(Id, PrologClause) | RestIndexed]) :-
    convert_terms(RawClause, [], _, PrologClause),
    NextId is Id + 1,
    index_and_convert_clauses(RestRaw, NextId, RestIndexed).

convert_term(var(VarName), VarMapIn, VarMapOut, PrologVar) :- !,
    (   member(VarName = PrologVar, VarMapIn) -> VarMapOut = VarMapIn
    ;   VarMapOut = [VarName = PrologVar | VarMapIn]
    ).
convert_term(Compound, VarMapIn, VarMapOut, Converted) :- compound(Compound), !,
    Compound =.. [Functor | RawArgs],
    convert_terms(RawArgs, VarMapIn, VarMapOut, ConvertedArgs),
    Converted =.. [Functor | ConvertedArgs].
convert_term(Constant, VarMap, VarMap, Constant).

convert_terms([], VarMap, VarMap, []).
convert_terms([Arg | RestArgs], VarMapIn, VarMapOut, [ConvertedArg | ConvertedRest]) :-
    convert_term(Arg, VarMapIn, VarMapMid, ConvertedArg),
    convert_terms(RestArgs, VarMapMid, VarMapOut, ConvertedRest).

fol_loop(Clauses, MaxId, History, OpsSoFar, TotalOps, Result, Trace) :-
    pick_shortest_unifiable_pair(Clauses, History, Id1, Id2, Clause1, Clause2, LitPos1, LitPos2), !,
    copy_term(Clause1, FreshClause1), copy_term(Clause2, FreshClause2),
    nth1(LitPos1, FreshClause1, Lit1, RestLits1), nth1(LitPos2, FreshClause2, Lit2, RestLits2),
    resolve_and_factor(RestLits1, RestLits2, Lit1, Lit2, Resolvent),
    NextOps is OpsSoFar + 1,
    NextHistory = [resolved(Id1, Id2, LitPos1, LitPos2) | History],
    copy_term(Resolvent, PrintableResolvent), numbervars(PrintableResolvent, 0, _),
    Step = step(NextOps, PrintableResolvent, resolved(Id1, Id2)),
    (   Resolvent == [] ->
        TotalOps = NextOps, Result = refutation_success, Trace = [Step]
    ;   (is_tautology(Resolvent) ; subsumed_by_existing(Resolvent, Clauses)) ->
        fol_loop(Clauses, MaxId, NextHistory, NextOps, TotalOps, Result, Trace)
    ;   NewId is MaxId + 1,
        fol_loop([clause(NewId, Resolvent) | Clauses], NewId, NextHistory, NextOps, TotalOps, Result, RestTrace),
        Trace = [Step | RestTrace]
    ).
fol_loop(_, _, _, OpsSoFar, OpsSoFar, refutation_failure, []).

pick_shortest_unifiable_pair(Clauses, History, Id1, Id2, Clause1, Clause2, LitPos1, LitPos2) :-
    findall(pair(CombinedLen, IdA, IdB, LitsA, LitsB, PosA, PosB),
        (   member(clause(IdA, LitsA), Clauses), member(clause(IdB, LitsB), Clauses), IdA < IdB,
            nth1(PosA, LitsA, LitA), nth1(PosB, LitsB, LitB),
            opposite_atoms(LitA, LitB, AtomA, AtomB),
            \+ \+ unify_with_occurs_check(AtomA, AtomB),
            \+ member(resolved(IdA, IdB, PosA, PosB), History),
            length(LitsA, LenA), length(LitsB, LenB), CombinedLen is LenA + LenB
        ),
        Candidates),
    Candidates \== [],
    sort(0, @=<, Candidates, [pair(_, Id1, Id2, Clause1, Clause2, LitPos1, LitPos2) | _]).

opposite_atoms(pos(Atom1), neg(Atom2), Atom1, Atom2).
opposite_atoms(neg(Atom1), pos(Atom2), Atom1, Atom2).

resolve_and_factor(RestLits1, RestLits2, Lit1, Lit2, Resolvent) :-
    opposite_atoms(Lit1, Lit2, Atom1, Atom2),
    unify_with_occurs_check(Atom1, Atom2),
    append(RestLits1, RestLits2, CombinedLits),
    sort(CombinedLits, Resolvent).

subsumed_by_existing(Resolvent, Clauses) :-
    member(clause(_, ExistingClause), Clauses),
    \+ \+ (numbervars(Resolvent, 0, _), subset(ExistingClause, Resolvent)), !.
