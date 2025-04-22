import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

KNOWLEDGE_RECOMMENDATIONS = {
    "name": "Kiến thức",
    "methods": [
        {
            "name": "Bài tập flashcard",
            "desc": "Sử dụng thẻ ghi nhớ vật lý hoặc kỹ thuật số để tự kiểm tra các thuật ngữ, công thức hoặc định nghĩa chính. Lặp lại thường xuyên, cách nhau giúp củng cố khả năng nhớ lại lâu dài.",
        },
        {
            "name": "Thiết bị ghi nhớ",
            "desc": "Tạo từ viết tắt, vần điệu hoặc gắn với một dấu mốc cụ thể (như \"PEMDAS\" cho thứ tự hoạt động). Trí nhớ giúp bạn truy xuất thông tin nhanh chóng bằng cách liên kết nó với một cụm từ hoặc mẫu dễ nhớ.",
        },
        {
            "name": "Tóm tắt việc ghi chú",
            "desc": "Viết tóm tắt ngắn gọn về những gì bạn đã học. Tự diễn đạt lại nội dung bằng ngôn ngữ của riêng mình giúp bạn củng cố khả năng ghi nhớ những điểm cần thiết.",
        },
    ],
}

APPLICATION_RECOMMENDATIONS = {
    "name": "Vận dụng",
    "methods": [
        {
            "name": "Học tập trên cơ sở giải quyết vấn đề (Problem-Based Learning - PBL)",
            "desc": "Giải quyết các vấn đề trong thế giới thực hoặc nghiên cứu tình huống yêu cầu sử dụng các khái niệm bạn đã được học. Cách tiếp cận thực hành này kết nối lý thuyết và thực hành.",
        },
        {
            "name": "Hướng dẫn Người Khác",
            "desc": "Giải thích các khái niệm cho bạn bè hoặc người trong gia đình. Hướng dẫn buộc bạn phải tổ chức kiến thức và thể hiện sự hiểu biết thực tế, điều này giúp tiếp thu kiến thức.",
        },
        {
            "name": "Mô phỏng hoặc Nhập vai",
            "desc": "Đặt mình vào một tình huống (ví dụ: đàm phán kinh doanh giả hoặc thí nghiệm khoa học) khi bạn phải áp dụng các khái niệm lý thuyết trong bối cảnh thực tế, củng cố khả năng sử dụng những gì bạn đã học.",
        },
    ],
}

COMPREHENSION_RECOMMENDATIONS = {
    "name": "Hiểu biết cao",
    "methods": [
        {
            "name": "Tranh biện",
            "desc": "Tham gia vào các cuộc tranh biện có cấu trúc hoặc thảo luận nhóm. Cân nhắc các lập luận đối lập, đặt câu hỏi cho các giả định và bảo vệ quan điểm dựa trên bằng chứng, rèn giũa tư duy phản biện.",
        },
        {
            "name": "Đánh giá hoặc phê bình ngang hàng",
            "desc": "Đánh giá bài làm của bạn cùng lớp hoặc đồng nghiệp và đưa ra phản hồi mang tính xây dựng. Đánh giá lập luận của người khác giúp bạn phát hiện ra những sai sót logic và củng cố kỹ năng đánh giá của chính mình.",
        },
        {
            "name": "So sánh độ tương phản",
            "desc": "Phác thảo sự tương đồng và khác biệt giữa các lý thuyết, khái niệm hoặc phương pháp tương đồng hoặc đối lập. Xác định sự khác biệt và tương đồng một cách chi tiết và cụ thể giúp bạn đánh giá giá trị và mức độ phù hợp.",
        },
    ],
}

RECOMMENDATIONS_BY_COMPLEXITY = {
    "knowledge": KNOWLEDGE_RECOMMENDATIONS,
    "Application": APPLICATION_RECOMMENDATIONS,
    "High Comprehension": COMPREHENSION_RECOMMENDATIONS,
}

def get_section3_figures(data):
    data['recommendation'] = RECOMMENDATIONS_BY_COMPLEXITY[data['skill_to_improve']]
    return data