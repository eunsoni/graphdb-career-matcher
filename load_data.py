"""모듈화된 데이터 로더
다른 모듈에서 import해서 사용할 수 있도록 load_from_files(driver, data_dir)를 제공합니다.
기존 CLI 동작은 그대로 유지됩니다.
"""

import os
import csv
import json
from neo4j import GraphDatabase


def load_technologies(tx, tech_rows):
    for row in tech_rows:
        tx.run(
            "MERGE (t:Technology {name: $name}) SET t += {category: $category, difficulty: $difficulty}",
            name=row["name"], category=row.get("category"), difficulty=row.get("difficulty")
        )


def load_learning_resources(tx, resources):
    for r in resources:
        tx.run(
            "MERGE (res:LearningResource {title: $title}) SET res += {type: $type, url: $url, level: $level}",
            title=r.get("title"), type=r.get("type"), url=r.get("url"), level=r.get("level")
        )
        covers = r.get("covers", [])
        for tech in covers:
            tx.run(
                "MATCH (res:LearningResource {title: $title}) MERGE (t:Technology {name: $tech}) MERGE (res)-[:COVERS]->(t)",
                title=r.get("title"), tech=tech
            )


def load_relations(tx, relations):
    for rel in relations:
        # 안전하게 관계 타입을 적용하기 위해 문자열을 그대로 합치지 않고 CASE로 처리
        rel_type = rel.get("rel_type")
        strength = rel.get("strength")
        if rel_type not in ("PREREQUISITE_FOR", "COMMONLY_USED_WITH", "ALTERNATIVE_TO"):
            rel_type = "COMMONLY_USED_WITH"
        params = {"from": rel.get("from"), "to": rel.get("to"), "strength": strength}
        tx.run(
            f"MATCH (a:Technology {{name: $from}}), (b:Technology {{name: $to}}) MERGE (a)-[r:{rel_type}]->(b) SET r.strength = $strength",
            **params
        )


def load_jobs(tx, jobs):
    for j in jobs:
        tx.run(
            "MERGE (job:Job {title: $title}) SET job += {company_type: $company_type, required_skills: $required_skills, preferred_skills: $preferred_skills, salary_range: $salary_range}",
            title=j.get("title"), company_type=j.get("company_type"), required_skills=j.get("required_skills", []),
            preferred_skills=j.get("preferred_skills", []), salary_range=j.get("salary_range")
        )


def read_csv(filepath):
    rows = []
    with open(filepath, newline='') as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)
    return rows


def read_resources_csv(filepath):
    rows = []
    with open(filepath, newline='') as f:
        reader = csv.DictReader(f)
        for r in reader:
            covers = [t.strip() for t in r.get("covers", "").split(";") if t.strip()]
            rows.append({
                "title": r.get("title"),
                "type": r.get("type"),
                "url": r.get("url"),
                "level": r.get("level"),
                "covers": covers
            })
    return rows


def load_from_files(driver, data_dir=None):
    """주어진 Neo4j 드라이버로 data 디렉터리의 CSV/JSON 파일을 읽어 적재합니다.
    반환값: dict (성공/실패 메시지)
    """
    if data_dir is None:
        data_dir = os.path.join(os.path.dirname(__file__), "data")

    tech_csv = os.path.join(data_dir, "technologies.csv")
    rel_csv = os.path.join(data_dir, "relations.csv")
    resources_csv = os.path.join(data_dir, "resources.csv")
    jobs_json = os.path.join(data_dir, "jobs.json")

    if not os.path.exists(tech_csv):
        return {"error": f"데이터 파일 없음: {tech_csv}"}

    with driver.session() as session:
        session.run("MATCH (n) DETACH DELETE n")

        tech_rows = read_csv(tech_csv)
        session.write_transaction(load_technologies, tech_rows)

        resources = read_resources_csv(resources_csv)
        session.write_transaction(load_learning_resources, resources)

        relations = read_csv(rel_csv)
        rels = []
        for r in relations:
            rels.append({
                "from": r.get("from"),
                "to": r.get("to"),
                "rel_type": r.get("rel_type"),
                "strength": r.get("strength")
            })
        session.write_transaction(load_relations, rels)

        with open(jobs_json) as jf:
            jobs = json.load(jf)
        session.write_transaction(load_jobs, jobs)

    return {"message": "🎯 CSV/JSON로부터 데이터 적재 완료"}


def main():
    NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")
    DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    print("Connecting to Neo4j:", NEO4J_URI)
    result = load_from_files(driver, DATA_DIR)
    print(result)
    driver.close()


if __name__ == '__main__':
    main()
