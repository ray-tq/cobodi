"""Documentation invariants only. No production training logic."""
import json
import re
import unittest
from pathlib import Path


class Contract(unittest.TestCase):
    def test_examples(self):
        doc=(Path(__file__).resolve().parents[1]/'docs/WORKOUT_PRESCRIPTION_SPEC.md').read_text(encoding='utf8')
        schema,examples=map(json.loads,re.findall(r'```json\s*(.*?)\s*```',doc,re.S))
        from jsonschema import Draft202012Validator
        Draft202012Validator.check_schema(schema)
        validator=Draft202012Validator(schema)
        for example in examples:
            validator.validate(example)
        self.assertEqual(len({x['name'] for x in examples}),10)

        def expand(step):
            group='repeat' in step
            contract=schema['$defs']['node']['oneOf'][0 if group else 1]
            self.assertTrue(set(contract['required'])<=step.keys())
            if group:
                self.assertGreater(step['repeat'],0)
                for i in range(step['repeat']):
                    for child in step['steps']:
                        if 'exercise' in child:
                            self.assertEqual(child['exercise']['sets'],step['repeat'])
                        yield from expand(child)
                    if i+1<step['repeat'] or step['after_last']:
                        yield from expand(step['recovery'])
            else:
                self.assertNotEqual('seconds' in step,'meters' in step)
                for k in ('rpe','hr_bpm','pace_s_km','pace_s_100m'):
                    if k in step:
                        self.assertLessEqual(*step[k])
                if 'exercise' in step:
                    e=step['exercise']
                    self.assertEqual(step['seconds'],e['reps']*(e['hold_s']+e['eccentric_s']+e['concentric_s']))
                yield step

        for item in examples:
            with self.subTest(item=item['name']):
                self.assertTrue(set(schema['required'])<=item.keys())
                steps=[leaf for s in item['steps'] for leaf in expand(s)]
                self.assertEqual((steps[0]['kind'],steps[-1]['kind']),('warm','cool'))
                fixed=sum(s.get('seconds',0) for s in steps)
                self.assertEqual(fixed,item['fixed_s'])
                segments=[s for s in steps if 'meters' in s]
                if item['distance_m'] is not None:
                    self.assertEqual(sum(s['meters'] for s in segments),item['distance_m'])
                for bound in (0,1):
                    total=fixed
                    for s in segments:
                        if 'pool_m' in item:
                            self.assertEqual(s['meters']%item['pool_m'],0)
                            total+=s['meters']*s['pace_s_100m'][bound]/100
                        else:
                            total+=s['meters']*s['pace_s_km'][bound]/1000
                    self.assertEqual(total,item['estimated_total_s'][bound])

    def test_negative_and_nested(self):
        from jsonschema import Draft202012Validator
        from copy import deepcopy
        doc=(Path(__file__).resolve().parents[1]/'docs/WORKOUT_PRESCRIPTION_SPEC.md').read_text(encoding='utf8')
        schema,items=map(json.loads,re.findall(r'```json\s*(.*?)\s*```',doc,re.S))
        validator=Draft202012Validator(schema)
        inner=deepcopy(items[0]['steps'][1])
        nested=deepcopy(items[0])
        nested['steps'][1]['steps']=[inner]
        validator.validate(nested)
        for field,bad in [('repeat',0),('repeat',101),('repeat','2'),('after_last',1),('recovery',{'kind':'work'})]:
            candidate=deepcopy(nested)
            candidate['steps'][1]['steps'][0][field]=bad
            self.assertFalse(validator.is_valid(candidate))
        for field,value in [('version','2.0'),('sport','bogus'),('name',''),('steps',[])]:
            self.assertFalse(validator.is_valid(dict(nested,**{field:value})))
        del nested['steps'][1]['after_last']
        self.assertFalse(validator.is_valid(nested))
