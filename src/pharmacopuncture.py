"""약침 진료 안내. 화면과 검색 결과가 같은 설명과 질문을 사용한다."""

PHARMACO = {
    "slug": "pharmacopuncture",
    "name": "약침 진료",
    "short": "일반 침과 약침의 차이, 진료 전 알릴 복용약과 알레르기, 비용과 시술 후 주의사항",
    "who": ["약침을 처음 받거나 이전에 불편한 반응이 있었던 분"],
    "image": "images/clinic/consult-room-1.webp",
    "image_alt": "연결한의원 청주오창 진료실",
    "title": "오창 약침 한의원 진료 안내 | 연결한의원 청주오창",
    "description": "청주 오창에서 약침 진료를 고민하신다면 일반 침과 약침의 차이, 알레르기와 복용약, 비용 확인 방법을 살펴보세요. 연결한의원 청주오창의 야간·주말 진료시간과 예약, 주차를 안내합니다.",
    "search_terms": "오창 약침 한의원, 청주 오창 약침, 약침 치료, 일반 침, 봉약침, 약침 비용, 약침 주의사항",
    "updated_at": "2027-01-02",
    "hero": "images/clinic/treatment-room-1.webp",
    "alt": "연결한의원 청주오창의 칸막이로 구분된 치료 공간",
    "faq": [
        ("약침 비용은 어떻게 확인하나요?",
         "진찰 후 어떤 약침을 어느 부위에 쓸지에 따라 비용이 달라질 수 있습니다. 시술을 결정하기 전에 약침 1회 비용과 진찰료, 함께 받는 치료를 포함해 오늘 부담할 총액을 확인해 주세요."),
        ("건강보험이나 실손보험이 적용되나요?",
         "일반 침과 약침은 보험 적용 기준이 다를 수 있습니다. 진료 항목별 급여·비급여 여부는 한의원에, 실손보험 보장 범위와 필요한 서류는 가입한 보험사에 확인해 주세요."),
        ("처음 방문한 날 꼭 약침을 받아야 하나요?",
         "진찰과 설명을 먼저 들으신 뒤 결정하실 수 있습니다. 주사가 부담스럽거나 전에 불편한 반응이 있었다면 말씀해 주세요. 일반 침 등 다른 방법이 적절한지도 함께 살핍니다."),
        ("약침은 몇 번 받아야 하나요?",
         "필요한 횟수와 간격은 증상과 진찰 결과에 따라 달라집니다. 다음 진료 때에는 팔을 올리거나 계단을 오를 때 어떤 변화가 있었는지, 불편한 반응이 있었는지 알려주세요. 경과를 보고 계속할지, 바꿀지, 중단할지 결정합니다."),
        ("교통사고로 방문할 때 무엇을 준비하나요?",
         "사고 날짜와 통증이 시작된 시점, 대인사고 접수번호와 보험사 담당자 연락처를 준비해 주세요. 자동차보험 적용 여부는 사고 접수 상태와 해당 진료 기준에 따라 확인합니다."),
    ],
}


def pharmacopuncture_nodes(origin):
    page = PHARMACO
    url = origin + "/services/" + page["slug"]
    crumbs = [("홈", origin + "/"), ("진료과목", origin + "/services/"), ("약침 진료", url)]
    return [
        {"@type": "WebPage", "dateModified": page["updated_at"],
         "primaryImageOfPage": {"@type": "ImageObject", "url": origin + "/" + page["hero"]},
         "breadcrumb": {"@id": url + "#breadcrumb"},
         "mainEntity": {"@type": "Service", "@id": url + "#service", "name": "약침 진료",
                        "url": url, "areaServed": "충청북도 청주시 청원구 오창읍",
                        "provider": {"@id": origin + "/#clinic"}}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "@id": url + "#breadcrumb",
         "itemListElement": [{"@type": "ListItem", "position": i, "name": label, "item": path}
                             for i, (label, path) in enumerate(crumbs, 1)]},
        {"@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq",
         "isPartOf": {"@id": url + "#webpage"}, "inLanguage": "ko-KR",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                        for q, a in page["faq"]]},
    ]
