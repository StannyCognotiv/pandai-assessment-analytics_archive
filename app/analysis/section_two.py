from scipy.stats import percentileofscore
from typing import Dict
import pandas as pd

def calculate_percent_correct_stats_by_topic_subtopic(df: pd.DataFrame) -> Dict:
    """
    Calculates overall statistics (min, 1st quartile, median, 3rd quartile, max, mean, std_dev)
    for percent correct scores by topic and subtopic.

    Args:
        df: The student performance dataframe with columns 'user_id', 'topic', 'sub_topic', 'obtained_score', 'total_score'.

    Returns:
        A dictionary of overall statistics by topic and subtopic.
        Example:
        {
            "topic_one": {
                "subtopic_one": {
                    "min": 0.5,
                    "first_q": 0.6,
                    "median": 0.7,
                    "third_q": 0.8,
                    "max": 0.9,
                    "mean":0.7,
                    "std_dev":0.1
                },
               "subtopic_two": {
                    "min": 0.1,
                    "first_q": 0.2,
                    "median": 0.3,
                    "third_q": 0.4,
                    "max": 0.5,
                    "mean":0.3,
                    "std_dev":0.1
                }
            }
        }
    """
    # data = df.copy() 
    grouped = df.groupby(['user_id', 'topic', 'sub_topic'])

    # Calculate total obtained score and total possible score for each group
    avg_scores = grouped.agg({
        'obtained_score': 'sum',
        'total_score': 'sum'
    }).reset_index()

    # Calculate percent correct based on sums
    avg_scores['percent_correct'] = (avg_scores['obtained_score'] / avg_scores['total_score']).fillna(0)

    overall_stats = {}
    topic_subtopic_pairs = df[['topic', 'sub_topic']].drop_duplicates()

    for _, row in topic_subtopic_pairs.iterrows():
        topic = row['topic']
        subtopic = row['sub_topic']

        topic_subtopic_scores = avg_scores[(avg_scores['topic'] == topic) & (avg_scores['sub_topic'] == subtopic)]['percent_correct']

        if topic not in overall_stats:
            overall_stats[topic] = {}

        if not topic_subtopic_scores.empty:
          
            overall_stats[topic][subtopic] = {
                "min": topic_subtopic_scores.min(),
                "first_q": topic_subtopic_scores.quantile(0.25),
                "median": topic_subtopic_scores.median(),
                "third_q": topic_subtopic_scores.quantile(0.75),
                "max": topic_subtopic_scores.max(),
                "mean": topic_subtopic_scores.mean(),
                "std_dev": topic_subtopic_scores.std()
            }
        else:
            overall_stats[topic][subtopic] = {
               "min": None,
                "first_q": None,
                "median": None,
                "third_q": None,
                "max": None,
                "mean": None,
                "std_dev": None
            }

    return overall_stats


def calculate_percent_correct_percentiles_batch_by_topic_subtopic(df: pd.DataFrame) -> Dict:
    """
    Calculates percentiles for correct scores by topic and subtopic.
    Higher score = higher percentile.

    Args:
        df: The student performance dataframe with columns 'user_id', 'topic', 'sub_topic', 'obtained_score', 'total_score'.

    Returns:
        A dictionary of percentiles and values by user_id, topic, and subtopic.
    """
    # data = df.copy() 
    grouped = df.groupby(['user_id', 'topic', 'sub_topic'])

    # Calculate total obtained score and total possible score for each group
    avg_scores = grouped.agg({
        'obtained_score': 'sum',
        'total_score': 'sum'
    }).reset_index()

    # Calculate percent correct based on sums
    avg_scores['percent_correct'] = avg_scores['obtained_score'] / avg_scores['total_score']
    result = {}
    
    # Get unique combinations of topic and subtopic
    topic_subtopic_pairs = df[['topic', 'sub_topic']].drop_duplicates()
    
    # For each user
    for user_id in df['user_id'].unique():
        user_result = {}
        
        # For each topic and subtopic combination
        for _, row in topic_subtopic_pairs.iterrows():
            topic = row['topic']
            subtopic = row['sub_topic']
            
            # Get all scores for this topic/subtopic across all users
            topic_subtopic_scores = avg_scores[
                (avg_scores['topic'] == topic) &
                (avg_scores['sub_topic'] == subtopic)
            ]['percent_correct'].fillna(0)
            
            # Get this user's score for this topic/subtopic
            user_score = avg_scores[
                (avg_scores['user_id'] == user_id) &
                (avg_scores['topic'] == topic) &
                (avg_scores['sub_topic'] == subtopic)
            ]['percent_correct']
            
            # If the user has a score for this topic/subtopic
            if not user_score.empty:
                user_score_val = user_score.iloc[0]
                
                # Calculate percentile (percentage of scores that are lower)
                if len(topic_subtopic_scores) > 1:  # Need at least 2 data points
                    std_dev_val = topic_subtopic_scores.std()
                    if std_dev_val == 0:
                        # All scores in topic_subtopic_scores are identical.
                        common_value = topic_subtopic_scores.iloc[0] # Safe due to len > 1
                        if user_score_val == common_value:
                            percentile = 50.0
                        elif user_score_val < common_value:
                            percentile = 0.0
                        else: # user_score_val > common_value
                            percentile = 100.0
                    else:
                        percentile = percentileofscore(topic_subtopic_scores, user_score_val, kind='rank')
                    
                    # Initialize topic if not already in results
                    if topic not in user_result:
                        user_result[topic] = {}
                    
                    # Add subtopic percentile
                    user_result[topic][subtopic] = {"percentile": round(percentile, 2), "value": user_score_val}
                else:
                    # Not enough data for comparison
                    if topic not in user_result:
                        user_result[topic] = {}
                    user_result[topic][subtopic] = {"percentile": "Insufficient data", "value": "Insufficient data"}
            else:
                # User has no score for this topic/subtopic
                if topic not in user_result:
                    user_result[topic] = {}
                user_result[topic][subtopic] = {"percentile": "Not attempted", "value": "Not attempted"}
        result[user_id] = user_result
    return result


def calculate_time_spent_stats_by_topic_subtopic(df: pd.DataFrame) -> Dict:
    """
    Calculates overall statistics (min, 1st quartile, median, 3rd quartile, max, mean, std_dev)
    for time spent by topic and subtopic.

    Args:
        df: The student performance dataframe with columns 'user_id', 'topic', 'sub_topic', 'time_taken'.

    Returns:
        A dictionary of overall statistics by topic and subtopic.
        Example:
        {
            "topic_one": {
                "subtopic_one": {
                    "min": 10,
                    "first_q": 20,
                    "median": 30,
                    "third_q": 40,
                    "max": 50,
                    "mean":30,
                    "std_dev":10
                }
            }
        }
    """
    # data = df.copy() 
    grouped = df.groupby(['user_id', 'topic', 'sub_topic'])

    # Calculate total time for each group
    total_times = grouped['time_taken'].sum().reset_index()

    overall_stats = {}
    topic_subtopic_pairs = df[['topic', 'sub_topic']].drop_duplicates()

    for _, row in topic_subtopic_pairs.iterrows():
        topic = row['topic']
        subtopic = row['sub_topic']

        topic_subtopic_times = total_times[(total_times['topic'] == topic) & (total_times['sub_topic'] == subtopic)]['time_taken']
        if topic not in overall_stats:
            overall_stats[topic] = {}

        if not topic_subtopic_times.empty:
          
            overall_stats[topic][subtopic] = {
                "min": round(topic_subtopic_times.min(), 1),
                "first_q": round(topic_subtopic_times.quantile(0.25), 1),
                "median": round(topic_subtopic_times.median(), 1),
                "third_q": round(topic_subtopic_times.quantile(0.75), 1),
                "max": round(topic_subtopic_times.max(), 1),
                "mean": round(topic_subtopic_times.mean(), 1),
                "std_dev": round(topic_subtopic_times.std(), 1)
            }
        else:
            overall_stats[topic][subtopic] = {
                "min": None,
                "first_q": None,
                "median": None,
                "third_q": None,
                "max": None,
                "mean": None,
                "std_dev": None
            }

    return overall_stats


def calculate_time_spent_percentiles_batch_by_topic_subtopic(df: pd.DataFrame) -> Dict:
    """
    Calculates percentiles for time spent by topic and subtopic.
    Lower time = higher percentile.

    Args:
        df: The student performance dataframe with columns 'user_id', 'topic', 'sub_topic', 'time_taken'.

    Returns:
        A dictionary of percentiles and values by user_id, topic, and subtopic.
    """
    # data = df.copy() 
    grouped = df.groupby(['user_id', 'topic', 'sub_topic'])
    
    # Calculate total time for each group
    total_times = grouped['time_taken'].sum().reset_index()
    result = {}
    
    # Get unique combinations of topic and subtopic
    topic_subtopic_pairs = df[['topic', 'sub_topic']].drop_duplicates()
    
    # For each user
    for user_id in df['user_id'].unique():
        user_result = {}
        
        # For each topic and subtopic combination
        for _, row in topic_subtopic_pairs.iterrows():
            topic = row['topic']
            subtopic = row['sub_topic']
            
            # Get all times for this topic/subtopic across all users who attempted it
            topic_subtopic_times = total_times[
                (total_times['topic'] == topic) &
                (total_times['sub_topic'] == subtopic)
            ]['time_taken'].fillna(0)
            
            # Get this user's time for this topic/subtopic
            user_time = total_times[
                (total_times['user_id'] == user_id) &
                (total_times['topic'] == topic) &
                (total_times['sub_topic'] == subtopic)
            ]['time_taken']
            
            # If the user has a time for this topic/subtopic
            if not user_time.empty and user_time.iloc[0] > 0:
                user_time_val = user_time.iloc[0]
                
                # Calculate percentile (percentage of times that are higher)
                # For time, LOWER is better so we want percentage of scores HIGHER than user
                if len(topic_subtopic_times) > 1:  # Need at least 2 data points
                    std_dev_val = topic_subtopic_times.std()
                    if std_dev_val == 0:
                        common_value = topic_subtopic_times.iloc[0]
                        if user_time_val == common_value:
                            percentile = 50.0
                        elif user_time_val < common_value: # Lower time is better
                            percentile = 100.0
                        else: # user_time_val > common_value
                            percentile = 0.0
                    else:
                        percentile = 100 - percentileofscore(topic_subtopic_times, user_time_val, kind='rank')
                    
                    # Initialize topic if not already in results
                    if topic not in user_result:
                        user_result[topic] = {}
                    
                    # Add subtopic percentile
                    user_result[topic][subtopic] = {"percentile": round(percentile, 2), "value": user_time_val}
                else:
                    # Not enough data for comparison
                    if topic not in user_result:
                        user_result[topic] = {}
                    user_result[topic][subtopic] = {"percentile": "Insufficient data", "value": "Insufficient data"}
            else:
                # User has no time for this topic/subtopic
                if topic not in user_result:
                    user_result[topic] = {}
                user_result[topic][subtopic] = {"percentile": "Not attempted", "value": "Not attempted"}
        result[user_id] = user_result
    return result


def calculate_percent_correct_stats_by_test(df: pd.DataFrame) -> Dict:
    """
    Calculates overall statistics (min, 1st quartile, median, 3rd quartile, max, mean, std_dev)
    for percent correct scores across the test.

    Args:
        df: The student performance dataframe with columns 'user_id', 'topic', 'sub_topic', 'obtained_score', 'total_score'.

    Returns:
        A dictionary of overall statistics for percent correct.
        Example:
        {
            "min": 0.5,
            "first_q": 0.6,
            "median": 0.7,
            "third_q": 0.8,
            "max": 0.9,
            "mean": 0.7,
            "std_dev": 0.1
        }
    """
    # data = df.copy() 
    grouped = df.groupby(['user_id'])

    # Calculate total obtained score and total possible score for each user
    avg_scores = grouped.agg({
        'obtained_score': 'sum',
        'total_score': 'sum'
    }).reset_index()

    # Calculate percent correct based on sums
    avg_scores['percent_correct'] = (avg_scores['obtained_score'] / avg_scores['total_score']).fillna(0)

    overall_percent_correct_scores = avg_scores['percent_correct']

    if not overall_percent_correct_scores.empty:
        overall_stats = {
            "min": overall_percent_correct_scores.min(),
            "first_q": overall_percent_correct_scores.quantile(0.25),
            "median": overall_percent_correct_scores.median(),
            "third_q": overall_percent_correct_scores.quantile(0.75),
            "max": overall_percent_correct_scores.max(),
            "mean": overall_percent_correct_scores.mean(),
            "std_dev": overall_percent_correct_scores.std()
        }
    else:
        overall_stats = {
            "min": None,
            "first_q": None,
            "median": None,
            "third_q": None,
            "max": None,
            "mean": None,
            "std_dev": None
        }

    return overall_stats


def calculate_percent_correct_percentile_batch_by_test(df: pd.DataFrame) -> Dict:
    """
    Calculates percentiles for correct scores across all topics and subtopics.
    Higher score = higher percentile.

    Args:
        df: The student performance dataframe with columns 'user_id', 'topic', 'sub_topic', 'obtained_score', 'total_score'.

    Returns:
        A dictionary of percentiles and values by user_id.
    """
    # data = df.copy() 
    grouped = df.groupby(['user_id'])

    # Calculate total obtained score and total possible score for each user
    avg_scores = grouped.agg({
        'obtained_score': 'sum',
        'total_score': 'sum'
    }).reset_index()

    # Calculate percent correct based on sums
    avg_scores['percent_correct'] = avg_scores['obtained_score'] / avg_scores['total_score']

    overall_percent_correct_scores = avg_scores['percent_correct'].fillna(0)
    result = {}
    for user_id in df['user_id'].unique():
      user_score = avg_scores[avg_scores['user_id'] == user_id]['percent_correct']

      if not user_score.empty:
        user_score_val = user_score.iloc[0]
        if len(overall_percent_correct_scores) > 1:
          std_dev_val = overall_percent_correct_scores.std()
          if std_dev_val == 0:
              # All scores in overall_percent_correct_scores are identical.
              common_value = overall_percent_correct_scores.iloc[0] # Safe due to len > 1
              if user_score_val == common_value:
                  percentile = 50.0
              elif user_score_val < common_value:
                  percentile = 0.0
              else: # user_score_val > common_value
                  percentile = 100.0
          else:
              percentile = percentileofscore(overall_percent_correct_scores, user_score_val, kind='rank')
          result[user_id] = {"percentile": round(percentile, 2), "value": user_score_val}
        else:
          result[user_id] = {"percentile": "Insufficient data", "value": "Insufficient data"}

      else:
        result[user_id] = {"percentile": "Not attempted", "value": "Not attempted"}
    return result

def calculate_time_spent_stats_by_test(df: pd.DataFrame) -> Dict:
    """
    Calculates overall statistics (min, 1st quartile, median, 3rd quartile, max, mean, std_dev)
    for time spent across all topics and subtopics.

    Args:
        df: The student performance dataframe with columns 'user_id', 'topic', 'sub_topic', 'time_taken'.

    Returns:
        A dictionary of overall statistics for time spent.
        Example:
        {
            "min": 10,
            "first_q": 20,
            "median": 30,
            "third_q": 40,
            "max": 50,
            "mean": 30,
            "std_dev": 10
        }
    """
    # data = df.copy() # Optimization: Removed df.copy()
    grouped = df.groupby(['user_id'])

    # Calculate total time for each user
    total_times = grouped['time_taken'].sum().reset_index()
    
    overall_times = total_times['time_taken']
    if not overall_times.empty:
      overall_stats = {
          "min": round(overall_times.min(), 1),
          "first_q": round(overall_times.quantile(0.25), 1),
          "median": round(overall_times.median(), 1),
          "third_q": round(overall_times.quantile(0.75), 1),
          "max": round(overall_times.max(), 1),
          "mean": round(overall_times.mean(), 1),
          "std_dev": round(overall_times.std(), 1)
      }
    else:
      overall_stats = {
          "min": None,
          "first_q": None,
          "median": None,
          "third_q": None,
          "max": None,
          "mean": None,
          "std_dev": None
      }

    return overall_stats


def calculate_time_spent_percentiles_batch_by_test(df: pd.DataFrame) -> Dict:
    """
    Calculates percentiles for time spent across all topics and subtopics.
    Lower time = higher percentile.

    Args:
        df: The student performance dataframe with columns 'user_id', 'topic', 'sub_topic', 'time_taken'.

    Returns:
        A dictionary of percentiles and values by user_id.
    """
    # data = df.copy() 
    grouped = df.groupby(['user_id'])

    # Calculate total time for each user
    total_times = grouped['time_taken'].sum().reset_index()
    overall_times = total_times['time_taken'].fillna(0)
    result = {}

    for user_id in df['user_id'].unique():
      user_time = total_times[total_times['user_id'] == user_id]['time_taken']

      if not user_time.empty and user_time.iloc[0] > 0 :
          user_time_val = user_time.iloc[0]
          if len(overall_times)>1:
              std_dev_val = overall_times.std()
              if std_dev_val == 0:
                  common_value = overall_times.iloc[0]
                  if user_time_val == common_value:
                      percentile = 50.0
                  elif user_time_val < common_value: # Lower time is better
                      percentile = 100.0
                  else: # user_time_val > common_value
                      percentile = 0.0
              else:
                  percentile = 100 - percentileofscore(overall_times, user_time_val, kind='rank')
              result[user_id] = {"percentile": round(percentile, 2), "value": user_time_val}
          else:
              result[user_id] = {"percentile": "Insufficient data", "value": "Insufficient data"}

      else:
          result[user_id] = {"percentile": "Not attempted", "value": "Not attempted"}
    return result


def calculate_percent_correct_stats_by_topic(df: pd.DataFrame) -> Dict:
    """
    Calculates overall statistics (min, 1st quartile, median, 3rd quartile, max, mean, std_dev)
    for percent correct scores by topic.

    Args:
        df: The student performance dataframe with columns 'user_id', 'topic', 'obtained_score', 'total_score'.

    Returns:
        A dictionary of overall statistics by topic.
        Example:
        {
            "topic_one": {
                "min": 0.5,
                "first_q": 0.6,
                "median": 0.7,
                "third_q": 0.8,
                "max": 0.9,
                "mean":0.7,
                "std_dev":0.1
            },
            "topic_two": {
                "min": 0.1,
                "first_q": 0.2,
                "median": 0.3,
                "third_q": 0.4,
                "max": 0.5,
                "mean":0.3,
                "std_dev":0.1
            }
        }
    """
    # data = df.copy() 
    grouped = df.groupby(['user_id', 'topic'])

    # Calculate total obtained score and total possible score for each group
    avg_scores = grouped.agg({
        'obtained_score': 'sum',
        'total_score': 'sum'
    }).reset_index()

    # Calculate percent correct based on sums
    avg_scores['percent_correct'] = (avg_scores['obtained_score'] / avg_scores['total_score']).fillna(0)

    overall_stats = {}
    topics = df['topic'].unique()

    for topic in topics:
        topic_scores = avg_scores[avg_scores['topic'] == topic]['percent_correct']

        if not topic_scores.empty:
            overall_stats[topic] = {
                "min": topic_scores.min(),
                "first_q": topic_scores.quantile(0.25),
                "median": topic_scores.median(),
                "third_q": topic_scores.quantile(0.75),
                "max": topic_scores.max(),
                "mean": topic_scores.mean(),
                "std_dev": topic_scores.std()
            }
        else:
            overall_stats[topic] = {
                "min": None,
                "first_q": None,
                "median": None,
                "third_q": None,
                "max": None,
                "mean": None,
                "std_dev": None
            }

    return overall_stats


def calculate_percent_correct_percentiles_batch_by_topic(df: pd.DataFrame) -> Dict:
    """
    Calculates percentiles for correct scores by topic.
    Higher score = higher percentile.

    Args:
        df: The student performance dataframe with columns 'user_id', 'topic', 'obtained_score', 'total_score'.

    Returns:
        A dictionary of percentiles and values by user_id and topic.
    """
    # data = df.copy() 
    grouped = df.groupby(['user_id', 'topic'])

    # Calculate total obtained score and total possible score for each group
    avg_scores = grouped.agg({
        'obtained_score': 'sum',
        'total_score': 'sum'
    }).reset_index()

    # Calculate percent correct based on sums
    avg_scores['percent_correct'] = avg_scores['obtained_score'] / avg_scores['total_score']
    result = {}
    
    # Get unique topics
    topics = df['topic'].unique()
    
    # For each user
    for user_id in df['user_id'].unique():
        user_result = {}
        
        # For each topic
        for topic in topics:
            # Get all scores for this topic across all users
            topic_scores = avg_scores[
                (avg_scores['topic'] == topic)
            ]['percent_correct'].fillna(0)
            
            # Get this user's score for this topic
            user_score = avg_scores[
                (avg_scores['user_id'] == user_id) &
                (avg_scores['topic'] == topic)
            ]['percent_correct']
            
            # If the user has a score for this topic
            if not user_score.empty:
                user_score_val = user_score.iloc[0]
                
                # Calculate percentile (percentage of scores that are lower)
                if len(topic_scores) > 1:  # Need at least 2 data points
                    std_dev_val = topic_scores.std()
                    if std_dev_val == 0:
                        # All scores in topic_scores are identical.
                        common_value = topic_scores.iloc[0] # Safe due to len > 1
                        if user_score_val == common_value:
                            percentile = 50.0
                        elif user_score_val < common_value:
                            percentile = 0.0
                        else: # user_score_val > common_value
                            percentile = 100.0
                    else:
                        percentile = percentileofscore(topic_scores, user_score_val, kind='rank')
                    
                    # Add topic percentile
                    user_result[topic] = {"percentile": round(percentile, 2), "value": user_score_val}
                else:
                    # Not enough data for comparison
                    user_result[topic] = {"percentile": "Insufficient data", "value": "Insufficient data"}
            else:
                # User has no score for this topic
                user_result[topic] = {"percentile": "Not attempted", "value": "Not attempted"}
        result[user_id] = user_result
    return result


def calculate_time_spent_stats_by_topic(df: pd.DataFrame) -> Dict:
    """
    Calculates overall statistics (min, 1st quartile, median, 3rd quartile, max, mean, std_dev)
    for time spent by topic.

    Args:
        df: The student performance dataframe with columns 'user_id', 'topic', 'time_taken'.

    Returns:
        A dictionary of overall statistics by topic.
        Example:
        {
            "topic_one": {
                "min": 10,
                "first_q": 20,
                "median": 30,
                "third_q": 40,
                "max": 50,
                "mean": 30,
                "std_dev": 10
            },
            "topic_two": {
                "min": 15,
                "first_q": 25,
                "median": 35,
                "third_q": 45,
                "max": 55,
                "mean": 35,
                "std_dev": 15
            }
        }
    """
    # data = df.copy() 
    grouped = df.groupby(['user_id', 'topic'])

    # Calculate total time for each group
    total_times = grouped['time_taken'].sum().reset_index()

    overall_stats = {}
    topics = df['topic'].unique()

    for topic in topics:
        topic_times = total_times[total_times['topic'] == topic]['time_taken']

        if not topic_times.empty:
            overall_stats[topic] = {
                "min": round(topic_times.min(), 1),
                "first_q": round(topic_times.quantile(0.25), 1),
                "median": round(topic_times.median(), 1),
                "third_q": round(topic_times.quantile(0.75), 1),
                "max": round(topic_times.max(), 1),
                "mean": round(topic_times.mean(), 1),
                "std_dev": round(topic_times.std(), 1)
            }
        else:
            overall_stats[topic] = {
                "min": None,
                "first_q": None,
                "median": None,
                "third_q": None,
                "max": None,
                "mean": None,
                "std_dev": None
            }

    return overall_stats


def calculate_time_spent_percentiles_batch_by_topic(df: pd.DataFrame) -> Dict:
    """
    Calculates percentiles for time spent by topic.
    Lower time = higher percentile.

    Args:
        df: The student performance dataframe with columns 'user_id', 'topic', 'time_taken'.

    Returns:
        A dictionary of percentiles and values by user_id and topic.
    """
    # data = df.copy() 
    grouped = df.groupby(['user_id', 'topic'])
    
    # Calculate total time for each group
    total_times = grouped['time_taken'].sum().reset_index()
    result = {}
    
    # Get unique topics
    topics = df['topic'].unique()
    
    # For each user
    for user_id in df['user_id'].unique():
        user_result = {}
        
        # For each topic
        for topic in topics:
            # Get all times for this topic across all users who attempted it
            topic_times = total_times[
                (total_times['topic'] == topic)
            ]['time_taken'].fillna(0)
            
            # Get this user's time for this topic
            user_time = total_times[
                (total_times['user_id'] == user_id) &
                (total_times['topic'] == topic)
            ]['time_taken']
            
            # If the user has a time for this topic
            if not user_time.empty and user_time.iloc[0] > 0:
                user_time_val = user_time.iloc[0]
                
                # Calculate percentile (percentage of times that are higher)
                # For time, LOWER is better so we want percentage of scores HIGHER than user
                if len(topic_times) > 1:  # Need at least 2 data points
                    std_dev_val = topic_times.std()
                    if std_dev_val == 0:
                        common_value = topic_times.iloc[0]
                        if user_time_val == common_value:
                            percentile = 50.0
                        elif user_time_val < common_value: # Lower time is better
                            percentile = 100.0
                        else: # user_time_val > common_value
                            percentile = 0.0
                    else:
                        percentile = 100 - percentileofscore(topic_times, user_time_val, kind='rank')
                    
                    # Add topic percentile
                    user_result[topic] = {"percentile": round(percentile, 2), "value": user_time_val}
                else:
                    # Not enough data for comparison
                    user_result[topic] = {"percentile": "Insufficient data", "value": "Insufficient data"}
            else:
                # User has no time for this topic
                user_result[topic] = {"percentile": "Not attempted", "value": "Not attempted"}
        result[user_id] = user_result
    return result


def generate_section_two(batch_df: pd.DataFrame) -> Dict:
    """
    Generates the 'section_two' dictionary, which contains batch analyses of student
    performance percentiles based on percent correct and time spent.

    This function provides comparative insights into how each student performs relative to 
    their peers in terms of accuracy and efficiency across different two levels:
    1. by entire test
    2. topics and subtopics

    Args:
        full_df: DataFrame with student performance data. Must include columns like
            'user_id', 'topic', 'sub_topic', 'obtained_score', 'total_score', 'time_taken'.

    Returns:
        A dictionary containing the 'section_two' data.
    """
    # Count unique students for notice logic
    num_students = batch_df['user_id'].nunique()
    
    section_two_dict = {
        "percent_correct": {}, 
        "time_spent": {},
        "student_count": num_students
        }
    
    section_two_dict["percent_correct"]["by_test"] = {}
    percent_correct_stats_by_test_dict = calculate_percent_correct_stats_by_test(batch_df)
    section_two_dict["percent_correct"]["by_test"]["overall"] = percent_correct_stats_by_test_dict
    percent_correct_percentile_batch_by_test_dict = calculate_percent_correct_percentile_batch_by_test(batch_df)
    section_two_dict["percent_correct"]["by_test"]["all_users"] = percent_correct_percentile_batch_by_test_dict

    section_two_dict["percent_correct"]["by_topic"] = {}
    percent_correct_stats_by_topic_dict = calculate_percent_correct_stats_by_topic(batch_df)
    section_two_dict["percent_correct"]["by_topic"]["overall"] = percent_correct_stats_by_topic_dict
    percent_correct_percentiles_batch_by_topic_dict = calculate_percent_correct_percentiles_batch_by_topic(batch_df)
    section_two_dict["percent_correct"]["by_topic"]["all_users"] = percent_correct_percentiles_batch_by_topic_dict

    section_two_dict["percent_correct"]["by_topic_and_subtopic"] = {}
    percent_correct_stats_by_topic_subtopic_dict = calculate_percent_correct_stats_by_topic_subtopic(batch_df)
    section_two_dict["percent_correct"]["by_topic_and_subtopic"]["overall"] = percent_correct_stats_by_topic_subtopic_dict
    percent_correct_percentiles_batch_by_topic_subtopic_dict = calculate_percent_correct_percentiles_batch_by_topic_subtopic(batch_df)
    section_two_dict["percent_correct"]["by_topic_and_subtopic"]["all_users"] = percent_correct_percentiles_batch_by_topic_subtopic_dict

    section_two_dict["time_spent"]["by_test"] = {}
    time_spent_stats_by_test_dict = calculate_time_spent_stats_by_test(batch_df)
    section_two_dict["time_spent"]["by_test"]["overall"] = time_spent_stats_by_test_dict
    time_spent_percentiles_batch_by_test_dict = calculate_time_spent_percentiles_batch_by_test(batch_df)
    section_two_dict["time_spent"]["by_test"]["all_users"] = time_spent_percentiles_batch_by_test_dict

    section_two_dict["time_spent"]["by_topic"] = {}
    time_spent_stats_by_topic_dict = calculate_time_spent_stats_by_topic(batch_df)
    section_two_dict["time_spent"]["by_topic"]["overall"] = time_spent_stats_by_topic_dict
    time_spent_percentiles_batch_by_topic_dict = calculate_time_spent_percentiles_batch_by_topic(batch_df)
    section_two_dict["time_spent"]["by_topic"]["all_users"] = time_spent_percentiles_batch_by_topic_dict

    section_two_dict["time_spent"]["by_topic_and_subtopic"] = {}
    time_spent_stats_by_topic_subtopic_dict = calculate_time_spent_stats_by_topic_subtopic(batch_df)
    section_two_dict["time_spent"]["by_topic_and_subtopic"]["overall"] = time_spent_stats_by_topic_subtopic_dict
    time_spent_percentiles_batch_by_topic_subtopic_dict = calculate_time_spent_percentiles_batch_by_topic_subtopic(batch_df)
    section_two_dict["time_spent"]["by_topic_and_subtopic"]["all_users"] = time_spent_percentiles_batch_by_topic_subtopic_dict

    return section_two_dict
