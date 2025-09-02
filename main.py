# main.py - Neo4j Graph Database 사용 버전

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from neo4j import GraphDatabase
import uvicorn
import os

app = FastAPI(
    title="Tech Stack Recommendation API with Neo4j",
    description="Neo4j Graph Database 기반 기술스택 추천 및 직무 매칭 서비스",
    version="2.0.0"
)

# ⚠️ 로컬 Neo4j 연결 정보
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "password"

# Neo4j 드라이버 초기화 (로컬 연결)
try:
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    # 연결 테스트
    with driver.session() as session:
        result = session.run("RETURN 1 as test")
        test_value = result.single()["test"]
        if test_value == 1:
            print("✅ 로컬 Neo4j 연결 및 쿼리 테스트 성공!")
        else:
            print("⚠️ 연결은 되지만 쿼리 결과 이상")
except Exception as e:
    print(f"❌ Neo4j 연결 실패: {e}")
    print("💡 'docker run neo4j' 명령으로 Neo4j를 먼저 실행하세요!")
    driver = None

# 데이터 모델
class UserTechStack(BaseModel):
    user_name: str
    technologies: List[str]
    experience_level: Optional[str] = "Intermediate"

class TechRecommendation(BaseModel):
    technology: str
    category: str
    reason: str
    difficulty: str
    prerequisites: List[str]

class JobRecommendation(BaseModel):
    job_title: str
    company_type: str
    required_skills: List[str]
    match_percentage: int
    missing_skills: List[str]

# Neo4j 초기 데이터 설정
def setup_graph_data():
    """Neo4j에 초기 그래프 데이터 생성"""
    if not driver:
        return {"error": "Neo4j 연결 없음"}
    
    with driver.session() as session:
        try:
            # 기존 데이터 삭제 (개발용)
            session.run("MATCH (n) DETACH DELETE n")
            
            # 기술 노드 생성
            session.run("""
            CREATE 
                (java:Technology {name: 'Java', category: 'Programming Language', difficulty: 'Medium'}),
                (python:Technology {name: 'Python', category: 'Programming Language', difficulty: 'Easy'}),
                (js:Technology {name: 'JavaScript', category: 'Programming Language', difficulty: 'Easy'}),
                (typescript:Technology {name: 'TypeScript', category: 'Programming Language', difficulty: 'Medium'}),
                (csharp:Technology {name: 'C#', category: 'Programming Language', difficulty: 'Medium'}),
                (go:Technology {name: 'Go', category: 'Programming Language', difficulty: 'Medium'}),
                (rust:Technology {name: 'Rust', category: 'Programming Language', difficulty: 'Hard'}),
                (kotlin:Technology {name: 'Kotlin', category: 'Programming Language', difficulty: 'Medium'}),
                (swift:Technology {name: 'Swift', category: 'Programming Language', difficulty: 'Medium'}),
                (flutter:Technology {name: 'Flutter', category: 'Mobile Framework', difficulty: 'Medium'}),
                (react:Technology {name: 'React', category: 'Frontend Framework', difficulty: 'Medium'}),
                (nextjs:Technology {name: 'Next.js', category: 'Frontend Framework', difficulty: 'Medium'}),
                (spring:Technology {name: 'Spring Boot', category: 'Backend Framework', difficulty: 'Medium'}),
                (django:Technology {name: 'Django', category: 'Backend Framework', difficulty: 'Medium'}),
                (node:Technology {name: 'Node.js', category: 'Backend Runtime', difficulty: 'Easy'}),
                (graphql:Technology {name: 'GraphQL', category: 'API', difficulty: 'Medium'}),
                (rest:Technology {name: 'REST', category: 'API', difficulty: 'Easy'}),
                (aws:Technology {name: 'AWS', category: 'Cloud Platform', difficulty: 'Hard'}),
                (gcp:Technology {name: 'GCP', category: 'Cloud Platform', difficulty: 'Hard'}),
                (azure:Technology {name: 'Azure', category: 'Cloud Platform', difficulty: 'Hard'}),
                (docker:Technology {name: 'Docker', category: 'DevOps', difficulty: 'Medium'}),
                (k8s:Technology {name: 'Kubernetes', category: 'DevOps', difficulty: 'Hard'}),
                (terraform:Technology {name: 'Terraform', category: 'DevOps', difficulty: 'Hard'}),
                (jenkins:Technology {name: 'Jenkins', category: 'CI/CD', difficulty: 'Medium'}),
                (helm:Technology {name: 'Helm', category: 'DevOps', difficulty: 'Medium'}),
                (prometheus:Technology {name: 'Prometheus', category: 'Monitoring', difficulty: 'Medium'}),
                (elastic:Technology {name: 'Elasticsearch', category: 'Monitoring', difficulty: 'Medium'}),
                (mysql:Technology {name: 'MySQL', category: 'Database', difficulty: 'Easy'}),
                (postgresql:Technology {name: 'PostgreSQL', category: 'Database', difficulty: 'Medium'}),
                (mongodb:Technology {name: 'MongoDB', category: 'Database', difficulty: 'Medium'}),
                (redis:Technology {name: 'Redis', category: 'Database', difficulty: 'Medium'}),
                (neo4j:Technology {name: 'Neo4j', category: 'Graph Database', difficulty: 'Hard'}),
                (spark:Technology {name: 'Apache Spark', category: 'Big Data', difficulty: 'Hard'}),
                (hadoop:Technology {name: 'Hadoop', category: 'Big Data', difficulty: 'Hard'}),
                (tensorflow:Technology {name: 'TensorFlow', category: 'ML Framework', difficulty: 'Hard'}),
                (pytorch:Technology {name: 'PyTorch', category: 'ML Framework', difficulty: 'Hard'})
            """)
            
            # 학습 경로 및 연관 관계 생성 
            session.run("""
            MATCH 
                (java:Technology {name: 'Java'}),
                (python:Technology {name: 'Python'}),
                (js:Technology {name: 'JavaScript'}),
                (typescript:Technology {name: 'TypeScript'}),
                (react:Technology {name: 'React'}),
                (nextjs:Technology {name: 'Next.js'}),
                (spring:Technology {name: 'Spring Boot'}),
                (django:Technology {name: 'Django'}),
                (node:Technology {name: 'Node.js'}),
                (graphql:Technology {name: 'GraphQL'}),
                (rest:Technology {name: 'REST'}),
                (aws:Technology {name: 'AWS'}),
                (gcp:Technology {name: 'GCP'}),
                (docker:Technology {name: 'Docker'}),
                (k8s:Technology {name: 'Kubernetes'}),
                (terraform:Technology {name: 'Terraform'}),
                (mysql:Technology {name: 'MySQL'}),
                (postgresql:Technology {name: 'PostgreSQL'}),
                (mongodb:Technology {name: 'MongoDB'}),
                (redis:Technology {name: 'Redis'}),
                (neo4j:Technology {name: 'Neo4j'}),
                (spark:Technology {name: 'Apache Spark'}),
                (tensorflow:Technology {name: 'TensorFlow'}),
                (pytorch:Technology {name: 'PyTorch'}),
                (flutter:Technology {name: 'Flutter'}),
                (kotlin:Technology {name: 'Kotlin'}),
                (swift:Technology {name: 'Swift'}),
                (go:Technology {name: 'Go'})
            CREATE
                (java)-[:PREREQUISITE_FOR {strength: 'High'}]->(spring),
                (python)-[:PREREQUISITE_FOR {strength: 'High'}]->(django),
                (js)-[:PREREQUISITE_FOR {strength: 'High'}]->(react),
                (js)-[:PREREQUISITE_FOR {strength: 'Medium'}]->(typescript),
                (react)-[:PREREQUISITE_FOR {strength: 'Medium'}]->(nextjs),
                (typescript)-[:PREREQUISITE_FOR {strength: 'Medium'}]->(nextjs),
                (node)-[:COMMONLY_USED_WITH {strength: 'High'}]->(graphql),
                (rest)-[:ALTERNATIVE_TO {strength: 'Medium'}]->(graphql),
                (spring)-[:COMMONLY_USED_WITH {strength: 'High'}]->(aws),
                (spring)-[:COMMONLY_USED_WITH {strength: 'Medium'}]->(docker),
                (django)-[:COMMONLY_USED_WITH {strength: 'Medium'}]->(postgresql),
                (docker)-[:PREREQUISITE_FOR {strength: 'High'}]->(k8s),
                (terraform)-[:COMMONLY_USED_WITH {strength: 'High'}]->(aws),
                (k8s)-[:COMMONLY_USED_WITH {strength: 'High'}]->(prometheus),
                (prometheus)-[:COMMONLY_USED_WITH {strength: 'Medium'}]->(elastic),
                (mysql)-[:PREREQUISITE_FOR {strength: 'Medium'}]->(postgresql),
                (mongodb)-[:ALTERNATIVE_TO {strength: 'Medium'}]->(postgresql),
                (redis)-[:COMMONLY_USED_WITH {strength: 'High'}]->(spring),
                (spark)-[:COMMONLY_USED_WITH {strength: 'High'}]->(hadoop),
                (python)-[:COMMONLY_USED_WITH {strength: 'High'}]->(pytorch),
                (python)-[:COMMONLY_USED_WITH {strength: 'High'}]->(tensorflow),
                (kotlin)-[:PREREQUISITE_FOR {strength: 'High'}]->(flutter),
                (swift)-[:PREREQUISITE_FOR {strength: 'High'}]->(flutter),
                (go)-[:COMMONLY_USED_WITH {strength: 'Medium'}]->(docker),
                (neo4j)-[:COMMONLY_USED_WITH {strength: 'Medium'}]->(python)
            """)
            
            # 학습 리소스(강의/문서) 노드 생성 및 연결
            session.run("""
            CREATE
                (course1:LearningResource {title: 'Java 기초부터 스프링까지', type: 'Course', url: 'https://example.com/java-spring', level: 'Intermediate'}),
                (course2:LearningResource {title: 'Python으로 배우는 데이터 처리', type: 'Course', url: 'https://example.com/python-data', level: 'Beginner'}),
                (course3:LearningResource {title: 'Docker & Kubernetes 실전', type: 'Course', url: 'https://example.com/docker-k8s', level: 'Advanced'}),
                (course4:LearningResource {title: 'React로 만드는 웹앱', type: 'Course', url: 'https://example.com/react', level: 'Intermediate'}),
                (doc1:LearningResource {title: 'GraphQL 공식 문서', type: 'Doc', url: 'https://graphql.org'}),
                (doc2:LearningResource {title: 'Neo4j 가이드', type: 'Doc', url: 'https://neo4j.com/docs/'})
            """)
            
            # 리소스와 기술 연결
            session.run("""
            MATCH (r:LearningResource {title: 'Java 기초부터 스프링까지'}), (t:Technology {name: 'Java'})
            CREATE (r)-[:COVERS]->(t)
            WITH r
            MATCH (r2:LearningResource {title: 'Python으로 배우는 데이터 처리'}), (p:Technology {name: 'Python'})
            CREATE (r2)-[:COVERS]->(p)
            WITH r2
            MATCH (r3:LearningResource {title: 'Docker & Kubernetes 실전'}), (d:Technology {name: 'Docker'}), (k:Technology {name: 'Kubernetes'})
            CREATE (r3)-[:COVERS]->(d), (r3)-[:COVERS]->(k)
            WITH r3
            MATCH (r4:LearningResource {title: 'React로 만드는 웹앱'}), (re:Technology {name: 'React'})
            CREATE (r4)-[:COVERS]->(re)
            WITH r4
            MATCH (doc:LearningResource {title: 'Neo4j 가이드'}), (ng:Technology {name: 'Neo4j'})
            CREATE (doc)-[:COVERS]->(ng)
            """)
            
            # 직무 노드 생성 (확장)
            session.run("""
            CREATE
                (backend:Job {
                    title: 'Backend Developer',
                    company_type: 'Tech Startup',
                    required_skills: ['Java', 'Spring Boot', 'MySQL'],
                    preferred_skills: ['AWS', 'Docker'],
                    salary_range: '4000-6000만원'
                }),
                (frontend:Job {
                    title: 'Frontend Developer', 
                    company_type: 'E-commerce',
                    required_skills: ['JavaScript', 'React'],
                    preferred_skills: ['TypeScript', 'Next.js'],
                    salary_range: '3500-5500만원'
                }),
                (fullstack:Job {
                    title: 'Full Stack Developer',
                    company_type: 'Fintech',
                    required_skills: ['Python', 'Django', 'React'],
                    preferred_skills: ['AWS', 'PostgreSQL'],
                    salary_range: '5000-7000만원'
                }),
                (devops:Job {
                    title: 'DevOps Engineer',
                    company_type: 'Enterprise',
                    required_skills: ['Docker', 'Kubernetes', 'AWS'],
                    preferred_skills: ['Python', 'Linux'],
                    salary_range: '6000-8000만원'
                }),
                (dataeng:Job {
                    title: 'Data Engineer',
                    company_type: 'Analytics',
                    required_skills: ['Python', 'Apache Spark', 'PostgreSQL'],
                    preferred_skills: ['Hadoop', 'Airflow'],
                    salary_range: '5500-7500만원'
                }),
                (mleng:Job {
                    title: 'Machine Learning Engineer',
                    company_type: 'AI Startup',
                    required_skills: ['Python', 'TensorFlow', 'PyTorch'],
                    preferred_skills: ['Docker', 'AWS'],
                    salary_range: '6000-9000만원'
                }),
                (mobile:Job {
                    title: 'Mobile Developer',
                    company_type: 'Mobile Startup',
                    required_skills: ['Kotlin', 'Swift', 'Flutter'],
                    preferred_skills: ['React', 'TypeScript'],
                    salary_range: '4000-6500만원'
                }),
                (sre:Job {
                    title: 'SRE / Site Reliability Engineer',
                    company_type: 'Enterprise',
                    required_skills: ['Kubernetes', 'Prometheus', 'Terraform'],
                    preferred_skills: ['Docker', 'GCP'],
                    salary_range: '7000-10000만원'
                }),
                (qa:Job {
                    title: 'QA Engineer',
                    company_type: 'Software Company',
                    required_skills: ['REST', 'Jenkins'],
                    preferred_skills: ['Selenium', 'PostgreSQL'],
                    salary_range: '3500-5500만원'
                })
            """)

            # 추가 기술/리소스/관계 더 생성 (메시징, 서버리스, 워크플로우, 테스트 도구 등)
            session.run("""
            CREATE
                (kafka:Technology {name: 'Kafka', category: 'Messaging', difficulty: 'Medium'}),
                (rabbitmq:Technology {name: 'RabbitMQ', category: 'Messaging', difficulty: 'Medium'}),
                (serverless:Technology {name: 'Serverless', category: 'Cloud Pattern', difficulty: 'Medium'}),
                (github_actions:Technology {name: 'GitHub Actions', category: 'CI/CD', difficulty: 'Easy'}),
                (airflow:Technology {name: 'Airflow', category: 'Workflow Orchestration', difficulty: 'Medium'}),
                (selenium:Technology {name: 'Selenium', category: 'Testing', difficulty: 'Medium'}),
                (github:Technology {name: 'GitHub', category: 'VCS', difficulty: 'Easy'})
            """)

            session.run("""
            MATCH
                (spark:Technology {name: 'Apache Spark'}),
                (kafka:Technology {name: 'Kafka'}),
                (hadoop:Technology {name: 'Hadoop'}),
                (airflow:Technology {name: 'Airflow'}),
                (rabbitmq:Technology {name: 'RabbitMQ'}),
                (node:Technology {name: 'Node.js'}),
                (java:Technology {name: 'Java'}),
                (selenium:Technology {name: 'Selenium'}),
                (github_actions:Technology {name: 'GitHub Actions'}),
                (serverless:Technology {name: 'Serverless'}),
                (k8s:Technology {name: 'Kubernetes'})
            CREATE
                (kafka)-[:COMMONLY_USED_WITH {strength: 'High'}]->(spark),
                (kafka)-[:COMMONLY_USED_WITH {strength: 'Medium'}]->(k8s),
                (rabbitmq)-[:COMMONLY_USED_WITH {strength: 'Medium'}]->(node),
                (rabbitmq)-[:COMMONLY_USED_WITH {strength: 'Medium'}]->(java),
                (airflow)-[:COMMONLY_USED_WITH {strength: 'High'}]->(spark),
                (airflow)-[:COMMONLY_USED_WITH {strength: 'Medium'}]->(hadoop),
                (airflow)-[:PREREQUISITE_FOR {strength: 'Medium'}]->(spark),
                (selenium)-[:COMMONLY_USED_WITH {strength: 'High'}]->(frontend),
                (github_actions)-[:COMMONLY_USED_WITH {strength: 'High'}]->(github),
                (serverless)-[:COMMONLY_USED_WITH {strength: 'Medium'}]->(aws)
            """)

            # 추가 학습 리소스와 연결
            session.run("""
            CREATE
                (course5:LearningResource {title: 'Kafka 실무 입문', type: 'Course', url: 'https://example.com/kafka', level: 'Intermediate'}),
                (course6:LearningResource {title: 'Airflow로 데이터 파이프라인 설계', type: 'Course', url: 'https://example.com/airflow', level: 'Intermediate'}),
                (course7:LearningResource {title: 'Serverless 아키텍처 이해', type: 'Course', url: 'https://example.com/serverless', level: 'Intermediate'}),
                (doc3:LearningResource {title: 'Selenium 가이드', type: 'Doc', url: 'https://www.selenium.dev/documentation/'})
            """)

            session.run("""
            MATCH (c5:LearningResource {title: 'Kafka 실무 입문'}), (k:Technology {name: 'Kafka'})
            CREATE (c5)-[:COVERS]->(k)
            WITH c5
            MATCH (c6:LearningResource {title: 'Airflow로 데이터 파이프라인 설계'}), (a:Technology {name: 'Airflow'})
            CREATE (c6)-[:COVERS]->(a)
            WITH c6
            MATCH (c7:LearningResource {title: 'Serverless 아키텍처 이해'}), (s:Technology {name: 'Serverless'})
            CREATE (c7)-[:COVERS]->(s)
            WITH c7
            MATCH (d:LearningResource {title: 'Selenium 가이드'}), (se:Technology {name: 'Selenium'})
            CREATE (d)-[:COVERS]->(se)
            """)

            # Job과 기술 간 명시적 관계 추가 (검색/추천을 더 정확하게)
            session.run("""
            MATCH (dataeng:Job {title: 'Data Engineer'}), (airflow:Technology {name: 'Airflow'}), (kafka:Technology {name: 'Kafka'})
            CREATE (dataeng)-[:REQUIRES]->(airflow), (dataeng)-[:REQUIRES]->(kafka)
            WITH dataeng
            MATCH (sre:Job {title: 'SRE / Site Reliability Engineer'}), (github_actions:Technology {name: 'GitHub Actions'}), (k8s:Technology {name: 'Kubernetes'})
            CREATE (sre)-[:REQUIRES]->(github_actions), (sre)-[:REQUIRES]->(k8s)
            WITH sre
            MATCH (qa:Job {title: 'QA Engineer'}), (selenium:Technology {name: 'Selenium'})
            CREATE (qa)-[:REQUIRES]->(selenium)
            """)
            
            return {"message": "🎯 Graph Database 초기화 완료!"}
            
        except Exception as e:
            return {"error": f"데이터 설정 실패: {e}"}

@app.get("/")
async def root():
    connection_status = "✅ 연결됨" if driver else "❌ 연결 안됨"
    return {
        "message": "🚀 Neo4j Graph Database 기반 Tech Stack Recommendation API",
        "neo4j_status": connection_status,
        "endpoints": {
            "/setup": "그래프 데이터 초기화 (POST)",
            "/technologies": "모든 기술 목록",
            "/recommend/technologies": "기술 추천 (POST)", 
            "/recommend/jobs": "직무 추천 (POST)",
            "/graph/stats": "그래프 통계",
            "/docs": "API 문서 (Swagger UI)"
        }
    }

@app.post("/setup")
async def setup_database():
    """Neo4j Graph Database 초기화"""
    if not driver:
        raise HTTPException(status_code=500, detail="Neo4j 연결이 필요합니다")
    
    result = setup_graph_data()
    return result

@app.get("/graph/stats")
async def get_graph_stats():
    """그래프 통계 조회"""
    if not driver:
        raise HTTPException(status_code=500, detail="Neo4j 연결이 필요합니다")
    
    with driver.session() as session:
        # 노드와 관계 통계
        result = session.run("""
        MATCH (n) 
        RETURN labels(n)[0] as node_type, count(n) as count
        ORDER BY count DESC
        """)
        
        node_stats = [{"type": record["node_type"], "count": record["count"]} 
                     for record in result]
        
        relationship_result = session.run("""
        MATCH ()-[r]->() 
        RETURN type(r) as relationship_type, count(r) as count
        ORDER BY count DESC
        """)
        
        rel_stats = [{"type": record["relationship_type"], "count": record["count"]} 
                    for record in relationship_result]
        
        return {
            "nodes": node_stats,
            "relationships": rel_stats,
            "message": "📊 Graph Database 통계"
        }

@app.get("/technologies")
async def get_all_technologies():
    """모든 기술 목록 조회"""
    if not driver:
        raise HTTPException(status_code=500, detail="Neo4j 연결이 필요합니다")
    
    with driver.session() as session:
        result = session.run("""
        MATCH (t:Technology)
        OPTIONAL MATCH (t)-[:PREREQUISITE_FOR]->(next:Technology)
        RETURN 
            t.name as name, 
            t.category as category, 
            t.difficulty as difficulty,
            collect(DISTINCT next.name) as next_technologies
        ORDER BY t.category, t.name
        """)
        
        technologies = []
        for record in result:
            technologies.append({
                "name": record["name"],
                "category": record["category"],
                "difficulty": record["difficulty"],
                "next_technologies": [t for t in record["next_technologies"] if t]
            })
    
    return {"technologies": technologies, "total": len(technologies)}

@app.post("/recommend/technologies", response_model=List[TechRecommendation])
async def recommend_technologies(user_tech: UserTechStack):
    """Neo4j Graph 기반 기술 추천"""
    if not driver:
        raise HTTPException(status_code=500, detail="Neo4j 연결이 필요합니다")
    
    with driver.session() as session:
        # Cypher 쿼리로 추천 기술 찾기
        result = session.run("""
        WITH $tech_list as user_techs
        UNWIND user_techs as tech_name
        MATCH (user_tech:Technology {name: tech_name})
        MATCH (user_tech)-[r:PREREQUISITE_FOR|COMMONLY_USED_WITH]->(recommended:Technology)
        WHERE NOT recommended.name IN user_techs
        RETURN DISTINCT 
            recommended.name as technology,
            recommended.category as category,
            recommended.difficulty as difficulty,
            type(r) as relation_type,
            r.strength as strength,
            collect(DISTINCT user_tech.name) as prerequisites
        ORDER BY 
            CASE WHEN r.strength = 'High' THEN 1 
                 WHEN r.strength = 'Medium' THEN 2 
                 ELSE 3 END,
            recommended.difficulty
        LIMIT 10
        """, tech_list=user_tech.technologies)
        
        recommendations = []
        for record in result:
            reason_map = {
                'PREREQUISITE_FOR': f"'{', '.join(record['prerequisites'])}' 기반으로 다음 단계 학습 가능",
                'COMMONLY_USED_WITH': f"'{', '.join(record['prerequisites'])}'와 함께 자주 사용되는 기술"
            }
            
            recommendations.append(TechRecommendation(
                technology=record['technology'],
                category=record['category'],
                difficulty=record['difficulty'],
                reason=reason_map.get(record['relation_type'], "연관 기술"),
                prerequisites=record['prerequisites']
            ))
    
    return recommendations

@app.post("/recommend/jobs", response_model=List[JobRecommendation])
async def recommend_jobs(user_tech: UserTechStack):
    """Neo4j Graph 기반 직무 추천"""
    if not driver:
        raise HTTPException(status_code=500, detail="Neo4j 연결이 필요합니다")
    
    with driver.session() as session:
        result = session.run("""
        MATCH (job:Job)
        WITH job, $tech_list as user_techs
        WITH job, user_techs,
             [skill IN job.required_skills WHERE skill IN user_techs] as matched_skills,
             [skill IN job.required_skills WHERE NOT skill IN user_techs] as missing_skills,
             size(job.required_skills) as total_required
        WITH job, matched_skills, missing_skills, total_required,
             (size(matched_skills) * 100 / total_required) as match_percentage
        WHERE match_percentage >= 30
        RETURN 
            job.title as job_title,
            job.company_type as company_type,
            job.required_skills as required_skills,
            job.salary_range as salary_range,
            match_percentage,
            missing_skills
        ORDER BY match_percentage DESC
        LIMIT 10
        """, tech_list=user_tech.technologies)
        
        job_recommendations = []
        for record in result:
            job_recommendations.append(JobRecommendation(
                job_title=record['job_title'],
                company_type=f"{record['company_type']} ({record.get('salary_range', 'N/A')})",
                required_skills=record['required_skills'],
                match_percentage=int(record['match_percentage']),
                missing_skills=record['missing_skills']
            ))
    
    return job_recommendations

@app.get("/test")
async def test_with_graph():
    """Neo4j Graph Database 테스트"""
    if not driver:
        return {"error": "Neo4j 연결이 필요합니다"}
    
    # 샘플 사용자로 테스트
    sample_user = UserTechStack(
        user_name="김개발자",
        technologies=["Java", "MySQL"],
        experience_level="Intermediate"
    )
    
    try:
        tech_recs = await recommend_technologies(sample_user)
        job_recs = await recommend_jobs(sample_user)
        
        return {
            "message": "🎯 Neo4j Graph Database 테스트 성공!",
            "sample_input": sample_user.model_dump(),  # dict() -> model_dump()
            "tech_recommendations": [rec.model_dump() for rec in tech_recs],  # dict() -> model_dump()
            "job_recommendations": [rec.model_dump() for rec in job_recs]  # dict() -> model_dump()
        }
    except Exception as e:
        return {"error": f"테스트 실패: {e}"}

# 앱 종료시 Neo4j 연결 해제
@app.on_event("shutdown")
async def shutdown_event():
    if driver:
        driver.close()
        print("Neo4j 연결 해제됨")

if __name__ == "__main__":
    print("🚀 Neo4j Graph Database 기반 기술스택 추천 API!")
    print(f"📊 Neo4j 연결 상태: {'✅' if driver else '❌'}")
    print("📖 API 문서: http://localhost:8000/docs")
    print("🧪 테스트: http://localhost:8000/test")
    uvicorn.run(app, host="0.0.0.0", port=8000)
