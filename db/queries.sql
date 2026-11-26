-- History, newest first
SELECT r.id, r.equation, b.status, b.balanced_equation, r.created_at
FROM reactions r JOIN balanced_results b ON b.reaction_id = r.id
ORDER BY r.id DESC;

-- Reactions with more than one balancing (null space dimension >= 2)
SELECT equation, nullity FROM reactions WHERE nullity >= 2;

-- Aggregation: reactions per status
SELECT status, COUNT(*) AS n FROM balanced_results GROUP BY status;

-- Most-used compounds
SELECT c.formula, COUNT(*) AS uses
FROM reaction_compounds rc JOIN compounds c ON c.id = rc.compound_id
GROUP BY c.formula ORDER BY uses DESC LIMIT 10;
