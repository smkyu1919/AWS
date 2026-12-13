# (1) AWS SDK for Python (boto3) 사용해 CloudWatch 클라이언트 생성
import boto3

cloudwatch = boto3.client('cloudwatch')


# (2) Lambda 함수의 진입점: EC2 종료 이벤트 발생 시 호출
def lambda_handler(event, context):
    # (3) event 객체에서 상세 정보 추출 (CloudTrail 이벤트 구조 기준)
    detail = event.get('detail', {})
    event_name = detail.get('eventName')

    # (4) 이벤트 이름이 'TerminateInstances'가 아니면 함수 종료 (불필요한 이벤트 필터링)
    if event_name != 'TerminateInstances':
        print("Skip - Not a termination event")
        return

    # (5) 종료된 인스턴스들의 ID 목록을 가져옴 (여러 개일 수 있음)
    instance_set = detail.get('requestParameters', {}).get('instancesSet', {}).get('items', [])

    # (6) 각 종료된 인스턴스에 대해 반복 처리
    for instance in instance_set:
        # (7) 인스턴스 ID 추출
        instance_id = instance.get('instanceId')
        if not instance_id:
            continue  # ID 없으면 skip

        # (8) CloudWatch에 등록된 모든 알람 정보 조회
        alarms = cloudwatch.describe_alarms()
        alarm_names_to_delete = []  # 삭제할 알람 이름 리스트 초기화

        # (9) 전체 알람 중, 해당 인스턴스 ID가 포함된 알람만 필터링
        for alarm in alarms['MetricAlarms']:
            if instance_id in alarm['AlarmName']:
                alarm_names_to_delete.append(alarm['AlarmName'])  # 삭제 대상으로 추가

        # (10) 삭제 대상 알람이 존재할 경우 실제 삭제 실행
        if alarm_names_to_delete:
            print(f"Deleting alarms: {alarm_names_to_delete}")
            cloudwatch.delete_alarms(AlarmNames=alarm_names_to_delete)
        else:
            # (11) 해당 인스턴스 관련 알람이 없는 경우 로그 출력
            print(f"No alarms found for instance {instance_id}")
