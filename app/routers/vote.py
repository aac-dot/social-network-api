

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Post, User, Vote
from app.oauth2 import get_current_active_user
from app.schemas import VoteRequest, VoteResponse


router = APIRouter(prefix='/votes', tags=['Votes'])

@router.post("/", status_code=status.HTTP_201_CREATED)
def make_vote(vote: VoteRequest, db: Session = Depends(get_db), user: User = Depends(get_current_active_user)):
    
    
    # Check if a post exists before vote in it.
    post = db.query(Post).filter(Post.id == vote.post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {vote.post_id} not found")
    
    # Users cannot vote on their own posts
    if post.owner_id == user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Users cannot vote on their on posts")
    
    vote_query = db.query(Vote).filter(Vote.post_id == vote.post_id, Vote.user_id == user.id).first()
    
    # If wanna like a post
    if vote.direction == 1:
        if vote_query:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already vote in the post")

        new_vote = Vote(post_id = vote.post_id, user_id=user.id)
        
        # Save in database
        db.add(new_vote)
        db.commit()
        db.refresh(new_vote)
        
        return {"message": "Successfully added vote"}
    
    # If wanna dislike a post
    else:
        if not vote_query:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="There is any vote of the user for the post")
        
        db.delete(vote_query)
        db.commit()
        
        return {"message": "Successfully updated vote"}