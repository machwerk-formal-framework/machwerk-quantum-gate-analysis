"""Second-edition counterexample checks, verified with independent oracles."""
import itertools
import unittest
from fractions import Fraction as F
from machwerk_quantum.core import (
    partition, factor_quantity, greatest_validity_domain,
    one_sided_zero, signed_transition_zero,
)
from machwerk_quantum.diagnostics import trd_graph, phase_fiber


def cycle_oracle(edges):
    """Independently enumerate every simple oriented cycle."""
    links = {}
    for u,v,r in edges:
        links[u,v]=F(r)
        links[v,u]=1/F(r)
    vs = sorted({v for e in edges for v in e[:2]})
    for n in range(3,len(vs)+1):
        for cyc in itertools.permutations(vs,n):
            if cyc[0] != min(cyc):
                continue
            product=F(1)
            for u,v in zip(cyc,cyc[1:]+cyc[:1]):
                if (u,v) not in links:
                    break
                product *= links[u,v]
            else:
                if product != 1:
                    return False
    return True


class AdversarialTests(unittest.TestCase):
    def test_graphs_all_four_vertex_cases(self):
        # Each possible undirected edge absent, or valued 1/2, 1, 2.
        pairs = list(itertools.combinations(range(4),2))
        for values in itertools.product((None,F(1,2),F(1),F(2)), repeat=6):
            edges = [(i,j,x) for (i,j),x in zip(pairs,values) if x is not None]
            actual = trd_graph(edges)
            self.assertEqual(actual["exactly_consistent"],cycle_oracle(edges),edges)
            # Reverse every orientation; compatibility and cycle rank must survive.
            rev=trd_graph([(j,i,1/x) for i,j,x in edges])
            self.assertEqual((rev["exactly_consistent"],rev["cycle_rank"]),
                             (actual["exactly_consistent"],actual["cycle_rank"]))

    def test_local_triangles_do_not_imply_global_closure(self):
        # A square, with a different auxiliary node per edge. Every local
        # triangle closes exactly; the square's product is 2*3*2/11 != 1.
        square=[("a","b",F(2)),("b","c",F(3)),
                ("c","d",F(2)),("d","a",F(1,11))]
        edges=[]
        for k,(i,j,x) in enumerate(square):
            aux=f"aux{k}"
            tri=[(i,j,x),(i,aux,x),(aux,j,F(1))]
            self.assertTrue(trd_graph(tri)["exactly_consistent"])
            edges.extend(tri)
        self.assertFalse(cycle_oracle(edges))
        self.assertFalse(trd_graph(edges)["exactly_consistent"])

    def test_minimum_and_duplicate(self):
        for edges in ([],[(0,1,1)],[(0,1,1),(1,2,1)]):
            self.assertEqual(trd_graph(edges)["cycle_rank"],0)
        self.assertEqual(trd_graph([(0,1,1),(1,2,1),(0,2,1)])["cycle_rank"],1)
        with self.assertRaises(ValueError):
            trd_graph([(0,1,2),(1,0,F(1,2))])

    def test_all_partial_maps_and_recoding(self):
        source=set(range(4))
        for values in itertools.product((None,0,1,2),repeat=4):
            pi={u:y for u,y in enumerate(values) if y is not None}
            a,b,c=partition(source,pi)
            self.assertEqual((a|b|c,a&b,a&c,b&c),(source,set(),set(),set()))
            for u in source:
                brute=sum(u in pi and pi[u]==y for y in pi.values())
                self.assertEqual(u in a,brute==1)
                self.assertEqual(u in b,brute>1)
                self.assertEqual(u in c,u not in pi)
            for perm in itertools.permutations(range(4)):
                g=dict(enumerate(perm))
                pi2={g[u]:7-y for u,y in pi.items()}
                self.assertEqual(partition(source,pi2),
                                 tuple({g[u] for u in s} for s in (a,b,c)))

    def test_four_types_combined_and_missing_z(self):
        source={"2D","3D-","3D0","3D+"}
        z={"3D-":-1,"3D0":0,"3D+":1}
        h={u:abs(v) for u,v in z.items()}
        transitions={"3D-":["3D0"],"3D0":["3D+"]}
        plane_proj={u:(0,0) for u in z}
        type1=one_sided_zero(h)
        type2=signed_transition_zero(z,transitions)
        _,type_o,type_p=partition(source,plane_proj)
        self.assertEqual(type1,type2)
        self.assertIn("3D0",type1 & type2 & type_o)
        self.assertEqual(type_p,{"2D"})
        self.assertNotIn("2D",type1)
        self.assertEqual(type_o & type_p,set())
        self.assertEqual(one_sided_zero({u:9*x for u,x in h.items()}),type1)
        self.assertEqual(signed_transition_zero({u:-3*x for u,x in z.items()},
                                                transitions),type2)
        # Both outgoing edges are NOT an allowed directed crossing.
        self.assertFalse(signed_transition_zero(z,{"3D0":["3D-","3D+"]}))
        # An absent relation is not a zero neighbor.
        self.assertFalse(signed_transition_zero(z,{"2D":["3D0"],"3D0":["3D+"]}))

    def test_type1_not_forced(self):
        for values in ({0:1,1:2},{0:0,1:0},{0:-1,1:0,2:1},{}):
            with self.assertRaises(ValueError):
                one_sided_zero(values)

    def test_fixed_point_vs_a_and_factorization(self):
        src={0,1,2,3,4}
        pi={0:0,1:1,2:2,3:2}
        self.assertEqual(partition(src,pi),({0,1},{2,3},{4}))
        self.assertEqual(greatest_validity_domain(src,pi,[{0:2,1:1,2:2,3:3}]),{1})
        self.assertEqual(factor_quantity(pi,{0:7,1:8,2:9,3:9}),{0:7,1:8,2:9})

    def test_quantum_exact_boundary_fiber(self):
        for a in map(lambda n:F(n,8),range(-8,9)):
            self.assertEqual(phase_fiber(a,a*a)["status"],"unique")
            low=2*a*a-1
            expected="unique" if abs(a)==1 else "two candidates"
            self.assertEqual(phase_fiber(a,low)["status"],expected)
            self.assertEqual(phase_fiber(a,low-F(1,100))["candidates"],[])
            self.assertEqual(phase_fiber(a,a*a+F(1,100))["candidates"],[])
