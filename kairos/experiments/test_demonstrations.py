"""Offline unit tests for the laboratory intervention."""
import copy
import unittest
from demonstrations import augment, contains_demo


def body(cmd="bash",read="read"):
    items = [{"type":"function","function":{"name":n,"parameters":{"type":"object","properties":{k:{"type":"string"}},"required":[k]}}}
             for n,k in [(cmd,"command"), (read,"path")]]
    msgs = [{"role":"system","content":"Synthetic test."}, {"role":"user","content":"Inspect a sample."},
            {"role":"assistant","tool_calls":[{"id":"id1","type":"function","function":{"name":read,"arguments":'{"path":"sample.txt"}'}}]},
            {"role":"tool","tool_call_id":"id1","content":"done"}]
    return {"model":"lab","tools":items,"messages":msgs}


class Demonstrations(unittest.TestCase):
    def test_isolated_and_stable(self):
        for cmd, read in [("bash","read"), ("terminal","read_file")]:
            p = body(cmd,read)
            original = copy.deepcopy(p)
            a, mode = augment(p)
            self.assertEqual(mode, "roles")
            self.assertEqual(original,p)
            self.assertEqual(p["messages"][1:],a["messages"][-3:])
            self.assertEqual(p["tools"],a["tools"])
            prefix = a["messages"][1:-3]
            end = augment(dict(p,messages=p["messages"][:2]))[0]
            self.assertEqual(end["messages"],a["messages"][:-2])
            self.assertTrue(contains_demo(prefix))
            self.assertFalse(contains_demo(p))
            calls = [c for m in prefix for c in m.get("tool_calls",[])]
            self.assertEqual([x["id"] for x in calls],[m["tool_call_id"] for m in prefix if m["role"]=="tool"])
            self.assertEqual({cmd,read},{c["function"]["name"] for c in calls})
            self.assertEqual(augment(a)[1],"collision")

    def test_no_forced_or_structured_request(self):
        for opts in (dict(tool_choice="required"),dict(tool_choice={"type":"function"}),dict(response_format={"type":"json_object"})):
            p = dict(body(),**opts)
            self.assertIs(augment(p)[0],p)

    def test_unknown_tools(self):
        p = body()
        p["tools"][0]["function"]["parameters"]["required"].append("user")
        self.assertEqual(augment(p)[1],"schema")
        self.assertEqual(augment(body("unknown"))[1],"schema")


if __name__=="__main__":
    unittest.main()
