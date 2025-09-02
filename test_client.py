# test_client.py - Neo4j Graph Database API 테스트 클라이언트

import requests
import json
import time
from typing import Dict, Any

API_BASE = "http://localhost:8000"

def print_section(title: str):
    """섹션 헤더 출력"""
    print(f"\n{'='*60}")
    print(f"🎯 {title}")
    print('='*60)

def print_result(response: requests.Response, title: str = "결과"):
    """API 응답 결과를 보기 좋게 출력"""
    print(f"\n📊 {title}:")
    if response.status_code == 200:
        print("✅ 성공!")
        data = response.json()
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(f"❌ 실패: {response.status_code}")
        print(response.text)
    return response.status_code == 200

def test_connection():
    """API 서버 연결 상태 확인"""
    print_section("API 서버 연결 테스트")
    
    try:
        response = requests.get(f"{API_BASE}/", timeout=5)
        return print_result(response, "서버 상태")
    except requests.exceptions.ConnectionError:
        print("❌ 서버가 실행되지 않았습니다!")
        print("💡 먼저 'python main.py'로 서버를 실행하세요!")
        return False
    except Exception as e:
        print(f"❌ 연결 오류: {e}")
        return False

def test_setup():
    """Neo4j 그래프 데이터 초기화 테스트"""
    print_section("그래프 데이터 초기화")
    
    response = requests.post(f"{API_BASE}/setup")
    success = print_result(response, "데이터 초기화")
    
    if success:
        # 데이터 초기화 후 잠시 대기
        print("⏳ 데이터 초기화 완료, 잠시 대기 중...")
        time.sleep(2)
    
    return success

def test_graph_stats():
    """그래프 통계 조회 테스트"""
    print_section("그래프 통계 조회")
    
    response = requests.get(f"{API_BASE}/graph/stats")
    return print_result(response, "그래프 통계")

def test_technologies():
    """기술 목록 조회 테스트"""
    print_section("기술 목록 조회")
    
    response = requests.get(f"{API_BASE}/technologies")
    success = print_result(response, "기술 목록")
    
    if success:
        data = response.json()
        print(f"\n📋 등록된 기술 요약:")
        for tech in data.get('technologies', []):
            next_techs = ", ".join(tech['next_technologies'][:3]) if tech['next_technologies'] else "없음"
            print(f"  • {tech['name']} ({tech['category']}) → {next_techs}")
    
    return success

def test_tech_recommendations():
    """기술 추천 테스트"""
    print_section("기술 추천 테스트")
    
    test_cases = [
        {
            "name": "Java 개발자",
            "data": {
                "user_name": "김자바",
                "technologies": ["Java", "MySQL"],
                "experience_level": "Intermediate"
            }
        },
        {
            "name": "JavaScript 개발자", 
            "data": {
                "user_name": "이자스",
                "technologies": ["JavaScript", "React"],
                "experience_level": "Beginner"
            }
        },
        {
            "name": "Python 개발자",
            "data": {
                "user_name": "박파이",
                "technologies": ["Python"],
                "experience_level": "Advanced"
            }
        }
    ]
    
    all_success = True
    
    for case in test_cases:
        print(f"\n🔍 {case['name']} 테스트")
        print(f"현재 기술: {', '.join(case['data']['technologies'])}")
        
        response = requests.post(f"{API_BASE}/recommend/technologies", json=case['data'])
        
        if response.status_code == 200:
            recommendations = response.json()
            if recommendations:
                print("✅ 추천 기술:")
                for i, rec in enumerate(recommendations[:5], 1):  # 상위 5개만
                    prereq = ", ".join(rec['prerequisites'])
                    print(f"  {i}. {rec['technology']} ({rec['category']})")
                    print(f"     - 난이도: {rec['difficulty']}")
                    print(f"     - 이유: {rec['reason']}")
                    print(f"     - 전제조건: {prereq}")
            else:
                print("📭 추천할 기술이 없습니다.")
        else:
            print(f"❌ 추천 실패: {response.status_code}")
            all_success = False
    
    return all_success

def test_job_recommendations():
    """직무 추천 테스트"""
    print_section("직무 추천 테스트")
    
    test_cases = [
        {
            "name": "풀스택 지향 개발자",
            "data": {
                "user_name": "김풀스택",
                "technologies": ["Java", "Spring Boot", "React", "MySQL"],
                "experience_level": "Intermediate"
            }
        },
        {
            "name": "백엔드 전문 개발자",
            "data": {
                "user_name": "이백엔드",
                "technologies": ["Python", "Django", "PostgreSQL"],
                "experience_level": "Advanced"
            }
        },
        {
            "name": "신입 개발자",
            "data": {
                "user_name": "박신입",
                "technologies": ["JavaScript"],
                "experience_level": "Beginner"
            }
        }
    ]
    
    all_success = True
    
    for case in test_cases:
        print(f"\n💼 {case['name']} 테스트")
        print(f"보유 기술: {', '.join(case['data']['technologies'])}")
        
        response = requests.post(f"{API_BASE}/recommend/jobs", json=case['data'])
        
        if response.status_code == 200:
            jobs = response.json()
            if jobs:
                print("✅ 추천 직무:")
                for i, job in enumerate(jobs, 1):
                    required = ", ".join(job['required_skills'])
                    missing = ", ".join(job['missing_skills']) if job['missing_skills'] else "없음"
                    print(f"  {i}. {job['job_title']} - {job['company_type']}")
                    print(f"     - 매칭도: {job['match_percentage']}%")
                    print(f"     - 필요 스킬: {required}")
                    print(f"     - 부족 스킬: {missing}")
            else:
                print("📭 매칭되는 직무가 없습니다.")
        else:
            print(f"❌ 직무 추천 실패: {response.status_code}")
            all_success = False
    
    return all_success

def test_comprehensive_scenario():
    """종합 시나리오 테스트"""
    print_section("종합 시나리오 테스트")
    
    print("📖 시나리오: 컴공과 학생이 취업 준비하는 과정")
    
    # 1단계: 현재 상황
    current_user = {
        "user_name": "김컴공",
        "technologies": ["Java", "MySQL"],
        "experience_level": "Intermediate"
    }
    
    print(f"\n1️⃣ 현재 상황: {', '.join(current_user['technologies'])} 보유")
    
    # 기술 추천 받기
    tech_response = requests.post(f"{API_BASE}/recommend/technologies", json=current_user)
    if tech_response.status_code == 200:
        tech_recs = tech_response.json()
        if tech_recs:
            next_tech = tech_recs[0]['technology']
            print(f"2️⃣ 다음 학습 추천: {next_tech}")
            
            # 기술을 추가한 상황으로 업데이트
            updated_user = current_user.copy()
            updated_user['technologies'].append(next_tech)
            
            print(f"3️⃣ {next_tech} 학습 후: {', '.join(updated_user['technologies'])}")
            
            # 업데이트된 스킬로 직무 추천
            job_response = requests.post(f"{API_BASE}/recommend/jobs", json=updated_user)
            if job_response.status_code == 200:
                jobs = job_response.json()
                if jobs:
                    best_job = jobs[0]
                    print(f"4️⃣ 최고 매칭 직무: {best_job['job_title']} ({best_job['match_percentage']}% 매칭)")
                    
                    if best_job['missing_skills']:
                        print(f"5️⃣ 추가 학습 필요: {', '.join(best_job['missing_skills'])}")
                    else:
                        print("5️⃣ 🎉 모든 요구사항 충족!")
                    
                    return True
    
    print("❌ 시나리오 테스트 실패")
    return False

def test_api_performance():
    """API 성능 테스트"""
    print_section("API 성능 테스트")
    
    test_user = {
        "user_name": "성능테스트",
        "technologies": ["Java", "Spring Boot", "MySQL"],
        "experience_level": "Intermediate"
    }
    
    # 기술 추천 성능 테스트
    print("⏱️ 기술 추천 응답 시간 측정 (5회 평균):")
    tech_times = []
    for i in range(5):
        start = time.time()
        response = requests.post(f"{API_BASE}/recommend/technologies", json=test_user)
        end = time.time()
        
        if response.status_code == 200:
            elapsed = (end - start) * 1000  # ms
            tech_times.append(elapsed)
            print(f"  시도 {i+1}: {elapsed:.2f}ms")
        else:
            print(f"  시도 {i+1}: 실패")
    
    if tech_times:
        avg_tech_time = sum(tech_times) / len(tech_times)
        print(f"📊 기술 추천 평균 응답 시간: {avg_tech_time:.2f}ms")
    
    # 직무 추천 성능 테스트
    print("\n⏱️ 직무 추천 응답 시간 측정 (5회 평균):")
    job_times = []
    for i in range(5):
        start = time.time()
        response = requests.post(f"{API_BASE}/recommend/jobs", json=test_user)
        end = time.time()
        
        if response.status_code == 200:
            elapsed = (end - start) * 1000  # ms
            job_times.append(elapsed)
            print(f"  시도 {i+1}: {elapsed:.2f}ms")
        else:
            print(f"  시도 {i+1}: 실패")
    
    if job_times:
        avg_job_time = sum(job_times) / len(job_times)
        print(f"📊 직무 추천 평균 응답 시간: {avg_job_time:.2f}ms")
        
        return avg_tech_time < 500 and avg_job_time < 500  # 500ms 이하면 성공
    
    return False

def run_all_tests():
    """모든 테스트 실행"""
    print("🚀 Neo4j Graph Database 기반 기술스택 추천 API 종합 테스트 시작!")
    
    test_results = []
    
    # 1. 연결 테스트
    test_results.append(("서버 연결", test_connection()))
    
    if not test_results[-1][1]:
        print("\n❌ 서버 연결 실패로 테스트 중단!")
        return
    
    # 2. 데이터 초기화
    test_results.append(("데이터 초기화", test_setup()))
    
    # 3. 그래프 통계
    test_results.append(("그래프 통계", test_graph_stats()))
    
    # 4. 기술 목록 조회
    test_results.append(("기술 목록", test_technologies()))
    
    # 5. 기술 추천 테스트
    test_results.append(("기술 추천", test_tech_recommendations()))
    
    # 6. 직무 추천 테스트
    test_results.append(("직무 추천", test_job_recommendations()))
    
    # 7. 종합 시나리오 테스트
    test_results.append(("종합 시나리오", test_comprehensive_scenario()))
    
    # 8. 성능 테스트
    test_results.append(("API 성능", test_api_performance()))
    
    # 결과 요약
    print_section("테스트 결과 요약")
    
    passed = sum(1 for _, result in test_results if result)
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 통과" if result else "❌ 실패"
        print(f"{test_name}: {status}")
    
    print(f"\n📊 전체 결과: {passed}/{total} 테스트 통과")
    
    if passed == total:
        print("🎉 모든 테스트 성공! Graph Database 추천 시스템이 완벽하게 작동합니다!")
        print("\n💡 다음 단계 제안:")
        print("  • 더 많은 기술과 직무 데이터 추가")
        print("  • 사용자 선호도 학습 기능 추가") 
        print("  • 실시간 채용 정보 연동")
        print("  • 웹 프론트엔드 개발")
    else:
        print("⚠️  일부 테스트 실패. 로그를 확인하여 문제를 해결하세요.")
    
    print(f"\n🔗 API 문서: http://localhost:8000/docs")
    print(f"🔗 직접 테스트: http://localhost:8000/test")

if __name__ == "__main__":
    run_all_tests()
